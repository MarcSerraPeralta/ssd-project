import sys
import pickle
from pathlib import Path

from functools import partial
import stim
import pymatching
import matplotlib.pyplot as plt
import numpy as np
import argparse
from stimbposd import BPOSD, detector_error_model_to_check_matrices
import time
import random
from qec_util.distance import get_circuit_distance
from ldpc import BpOsdDecoder, BpDecoder

from scipy.stats import norm
# idk some gpt stuff here to be able to import the girls
# Adds '/home/lisu/CodingProjects/ssd-project' to the Python path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.append(str(root_dir))

# Add fault_tolerance so 'custom_gates.py' can find 'permutations' directly
fault_tolerance_dir = root_dir / "fault_tolerance"
if str(fault_tolerance_dir) not in sys.path:
    sys.path.append(str(fault_tolerance_dir))

from surface_sim.layouts import ssd_code
from surface_sim.models import MovableQubitsCircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.small_stellated_dodecahedron_code import gate_to_iterator, log_fold_trans_s0_iterator, log_fold_trans_s1_iterator, log_fold_trans_s2_iterator, log_fold_trans_s3_iterator, log_fold_trans_s4_iterator, log_fold_trans_s5_iterator, log_fold_trans_s6_iterator, log_fold_trans_s7_iterator, log_fold_trans_s8_iterator, log_fold_trans_s9_iterator, log_fold_trans_hs0_iterator, log_fold_trans_hs1_iterator, log_fold_trans_hs2_iterator, log_fold_trans_hs3_iterator, log_fold_trans_hs4_iterator, log_fold_trans_hs5_iterator, log_fold_trans_hs6_iterator, log_fold_trans_hs7_iterator, log_fold_trans_hs8_iterator, log_fold_trans_hs9_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.layouts.layout import Layout

from fault_tolerance.permutations import generate_group, generate_dualities, get_correspondences_X_to_Z, get_correspondences_Z_to_X, get_qubits_H, get_stabilizers_H, get_qubits_S, get_stabilizers_S, get_S_gates, get_qubits_HS, get_stabilizers_HS, get_HS_gates, r, s, tau_0
from fault_tolerance.custom_gates import construct_set_hs, construct_set_s



file_path = "depth6_id334_ft-True.pickle"
with open(file_path, 'rb') as f:
    INTERACTION_ORDER = pickle.load(f)

PROB = 0.001

# SHOT_CNT = 10000

probs = [0.000001, 0.000005, 0.00001, 0.00005, 0.0001, 0.0005, 0.001]
# shot_cnts = [1000000000, 100000000, 100000000, 1000000, 1000000, 10000, 10000]
shot_cnts = [1000000, 1000000, 1000000, 1000000, 100000, 10000, 10000]


# shot_cnts = [10000000, 10000000, 10000000, 1000000, 100000, 10000, 10000]


def build_schedule(layout: Layout, gate_to_iterator: dict[str, LogOpCallable], fold_trans_gate_indices: list):
    group60 = generate_group([r, s])
    dualities = generate_dualities(group60)

    correspondences_X_to_Z = get_correspondences_X_to_Z(dualities)
    correspondences_Z_to_X = get_correspondences_Z_to_X(dualities)

    for index_tau in range(10):
        set_fold_trans_s = construct_set_s(correspondences_X_to_Z, dualities, index_tau)
        set_fold_trans_s(layout, index_tau)
        set_fold_trans_hs = construct_set_hs(correspondences_Z_to_X, dualities, index_tau)
        set_fold_trans_hs(layout, index_tau)

    log_fold_trans_s_iterator_list = [
        log_fold_trans_s0_iterator,
        log_fold_trans_s1_iterator, 
        log_fold_trans_s2_iterator,
        log_fold_trans_s3_iterator,
        log_fold_trans_s4_iterator,
        log_fold_trans_s5_iterator, 
        log_fold_trans_s6_iterator,
        log_fold_trans_s7_iterator,
        log_fold_trans_s8_iterator, 
        log_fold_trans_s9_iterator
    ]
    log_fold_trans_hs_iterator_list = [
        log_fold_trans_hs0_iterator,
        log_fold_trans_hs1_iterator,
        log_fold_trans_hs2_iterator,
        log_fold_trans_hs3_iterator,
        log_fold_trans_hs4_iterator,
        log_fold_trans_hs5_iterator,
        log_fold_trans_hs6_iterator,
        log_fold_trans_hs7_iterator, 
        log_fold_trans_hs8_iterator,
        log_fold_trans_hs9_iterator
    ]
    
    instructions =  [
        (noiseless(gate_to_iterator[f"RZ"]), layout),
        (noiseless(gate_to_iterator["TICK"]), layout), 
        (noiseless(gate_to_iterator["TICK"]), layout), 
    ] 

    for index in fold_trans_gate_indices:
        if index < 10:
            instructions += [(log_fold_trans_s_iterator_list[index], layout), (gate_to_iterator["TICK"], layout)]
        else: 
            instructions += [(log_fold_trans_hs_iterator_list[index - 10], layout), (gate_to_iterator["TICK"], layout)]

    for index in reversed(fold_trans_gate_indices):
        if index < 10:
            instructions += [(noiseless(log_fold_trans_s_iterator_list[index]), layout), (noiseless(gate_to_iterator["TICK"]), layout)]
        else: 
            instructions += [(noiseless(log_fold_trans_hs_iterator_list[index - 10]), layout), (noiseless(gate_to_iterator["TICK"]), layout)]
    

    instructions += [   
        (noiseless(gate_to_iterator["TICK"]), layout),
        (noiseless(gate_to_iterator[f"MZ"]), layout)
    ]

    return schedule_from_instructions(instructions)

def check_weight1_errors(dem):
    mats = detector_error_model_to_check_matrices(dem)
    check_matrix = mats.check_matrix
    observables_matrix = mats.observables_matrix

    decoder = BpOsdDecoder(
        pcm=mats.check_matrix, 
        error_channel=list(mats.priors),
        max_iter=500,
        schedule="serial_horizontal",
        gamma=.85,
        ms_scaling_factor=0.0,
        bp_method="ms",
        osd_order=0,
    )

    err = [0 for _ in range(check_matrix.shape[1])]
    for i in range(check_matrix.shape[1]):
        # with open("checked_errors.txt", "a") as file:
        #     file.write(f"{i}\n")

        err[i] = 1

        syndrome = check_matrix @ err
        corr = decoder.decode(syndrome)
        residual_err = (err + corr) % 2
        err_on_observables = (observables_matrix @ residual_err) % 2

        # print(f"len(err) = {len(err)}")
        # print(f"len(syndrome) = {len(syndrome)}")
        # print(f"len(corr) = {len(corr)}")
        # print(f"len(residual_err) = {len(residual_err)}")
        # print(f"err_on_observables = {err_on_observables}")

        # with open("checked_errors.txt", "a") as file:
        #     file.write(f"{i}, {err_on_observables} \n")

        if any(err_on_observables):
            with open("bad_errors.txt", "a") as file:
                file.write(f"{i}, {err_on_observables} \n")
        
        err[i] = 0


def simulate_log_op_from_gate_list(fold_trans_gate_indices: list):
    layout = ssd_code(interaction_order=INTERACTION_ORDER)

    model = MovableQubitsCircuitNoiseModel(layout.qubit_inds)
    model.setup.set_var_param("prob", PROB)

    detectors = Detectors.from_layouts(layout)

    GATE_TO_ITERATOR = gate_to_iterator.copy()
    schedule = build_schedule(layout, GATE_TO_ITERATOR, fold_trans_gate_indices)
    
    start_time = time.time()
    ssd_circuit = experiment_from_schedule(schedule, model, detectors)
    # with open("circuit.txt", "a") as file:
    #     file.write(str(ssd_circuit))
    sampler = ssd_circuit.compile_detector_sampler()
    detectors, observables = sampler.sample(
        shots=1,
        separate_observables=True
    )

    dem = ssd_circuit.detector_error_model(decompose_errors=False)
    mats = detector_error_model_to_check_matrices(dem)

    check_weight1_errors(dem)

    # decoder = BpOsdDecoder(
    #     pcm=mats.check_matrix, 
    #     error_channel=list(mats.priors),
    #     max_iter=500,
    #     schedule="serial_horizontal",
    #     gamma=.05,
    #     ms_scaling_factor=0.0,
    #     bp_method="ms",
    #     osd_order=0,
    # )

    # predicted = decoder.decode_batch(detectors)
    # cnt = 0
    # for i in range(len(predicted)):
    #     logical_errors = predicted[i] ^ observables[i]
    #     if 1 in logical_errors[:4]:
    #         cnt += 1

    end_time = time.time()
    # with open("gate_ssd.txt", "a") as file:
    #     file.write(f"({PROB}, {end_time - start_time}, {cnt}, {len(predicted)})\n")


def find_best_gamma(dem):
    mats = detector_error_model_to_check_matrices(dem)
    check_matrix = mats.check_matrix
    observables_matrix = mats.observables_matrix

    best_gamma = 0.0
    best_err_cnt = 1e10

    for gamma in range(50, 100, 5):
        gamma = gamma / 1000
        decoder = BpOsdDecoder(
            pcm=mats.check_matrix, 
            error_channel=list(mats.priors),
            max_iter=500,
            schedule="serial_horizontal",
            gamma=gamma,
            ms_scaling_factor=0.0,
            bp_method="ms",
            osd_order=0,
        )

        cnt = 0
        err = [0 for _ in range(check_matrix.shape[1])]
        for i in range(check_matrix.shape[1]):
            err[i] = 1

            syndrome = check_matrix @ err
            corr = decoder.decode(syndrome)
            residual_err = (err + corr) % 2
            err_on_observables = (observables_matrix @ residual_err) % 2

            if any(err_on_observables):
                cnt += 1
            
            err[i] = 0
        
        if cnt < best_err_cnt:
            best_err_cnt = cnt
            best_gamma = gamma
    
    return best_gamma, best_err_cnt


def simulate_log_op_from_circuit(code: str, circuit_index: int, prob: float):
    print("in sim log op circuit")
    # circuit = stim.Circuit.from_file(f"../decomposition/circuits/{code}/gate_{circuit_index}_prob_{prob}.txt")
    circuit = stim.Circuit.from_file("../decomposition/circuit_aux.txt")

    # 2. Generate the timeslice diagram object
    diagram = circuit.diagram("timeslice-svg")

    # 3. Save it to an SVG file
    with open("timeslice_diagram.svg", "w") as f:
        f.write(str(diagram))

    start_time = time.time()

    sampler = circuit.compile_detector_sampler()
    detectors, observables = sampler.sample(
        shots=shot_cnts[probs.index(prob)],
        separate_observables=True
    )

    dem = circuit.detector_error_model(decompose_errors=False)
    mats = detector_error_model_to_check_matrices(dem)
    check_matrix = mats.check_matrix
    observables_matrix = mats.observables_matrix

    gamma, undecodable_weight1_error_cnt = find_best_gamma(dem)
    # gamma = 0.05
    # undecodable_weight1_error_cnt = -1
    # print(f"VEZI CA GAMMA E FIXAT gamma = {gamma}")

    decoder = BpOsdDecoder(
        pcm=check_matrix, 
        error_channel=list(mats.priors),
        max_iter=500,
        schedule="serial_horizontal",
        gamma=gamma,
        ms_scaling_factor=0.0,
        bp_method="ms",
        osd_method="osd_e",
        osd_order=0,
    )

    # syndrome = check_matrix @ err
    # corr = decoder.decode(syndrome)
    # residual_err = (err + corr) % 2
    # err_on_observables = (observables_matrix @ residual_err) % 2

    cnt = 0
    for i in range(len(detectors)):
        syndrome = detectors[i]
        actual_observables = observables[i]

        predicted_error = decoder.decode(syndrome)
        predicted_observables = (observables_matrix @ predicted_error) % 2

        logical_errors = predicted_observables ^ actual_observables
        if 1 in logical_errors[:4]:
            cnt += 1

    # predicted = decoder.decode_batch(detectors)
    # cnt = 0
    # for i in range(len(predicted)):
    #     logical_errors = predicted[i] ^ observables[i]
    #     if 1 in logical_errors[:4]:
    #         cnt += 1

    end_time = time.time()

    # with open(f"{code}_circuits_decoded.txt", "a") as file:
    #     file.write(f"({circuit_index}, {prob}, {gamma}, {undecodable_weight1_error_cnt}, {end_time - start_time}, {cnt}, {len(detectors)}),\n")
    



if __name__ == "__main__":
    code = "sc"
    # for circuit_index in range(1000):
    # for prob in probs:
    #     simulate_log_op_from_circuit(code, 10, prob)
    simulate_log_op_from_circuit("ssd", 0, 0.0001)

    # gates = [
    #     [2, 4, 7, 8, 10, 11, 15, 17, 3, 6, 11, 19], 
    #     [11, 12, 13, 14, 16, 19, 5, 12, 14, 15, 17, 0, 3, 5, 6, 10, 14, 16, 17, 18], 
    #     [11, 12, 13, 14, 16, 19, 0, 1, 12, 6, 8, 12, 13],
    #     [11, 12, 13, 14, 16, 19, 0, 2, 4, 6, 11, 3, 7, 8, 9, 14, 15, 17, 18],
    #     [1, 3, 2, 8, 16, 2, 4, 5, 12, 13, 17, 18],
    #     [11, 12, 13, 14, 16, 19, 0, 2, 4, 10, 14, 18, 0, 1, 3, 10, 12, 16, 17, 18],
    #     [11, 12, 13, 14, 16, 19, 0, 1, 3, 5, 7, 9, 16, 0, 4, 5, 7, 10, 15, 18],
    #     [5, 7, 8, 13, 14, 3, 4, 1, 8, 10, 13, 15, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    #     [2, 4, 13, 15, 2, 3, 4, 7, 10, 11, 15, 17, 13, 19, 0, 6],
    #     [10, 12, 0, 5, 9, 11, 12, 13, 14, 15, 18, 0, 3, 6, 9, 17],
    #     [0, 2, 5, 17, 19, 4, 6, 7, 12, 13, 15] 
    # ]

    # with open("checked_errors.txt", "a") as file:
    #     file.write("i started\n")

    # probs = [0.000001, 0.000005, 0.00001, 0.00005, 0.0001, 0.0005, 0.001]
    # shot_cnts = [10000000, 10000000, 10000000, 1000000, 100000, 10000, 10000, 1000, 1000]

    # for i in range(2, 3):
    #     PROB = probs[i]
    #     SHOT_CNT = shot_cnts[i]
    #     simulate_log_op(gates[-1])


    # gate = [0, 3, 13, 10, 0, 14, 8, 15, 16, 19, 6, 16]
    # for i in range(len(gate) + 1, 25):
    #     if i == 1:
    #         gate.append(random.randint(0, 19))
    #         simulate_log_op(gate)
    #         continue
    #     last_index = gate[i - 2]
    #     next_index = random.randint(0, 18)
    #     if next_index >= last_index:
    #         next_index += 1
    #     gate.append(next_index)
    #     simulate_log_op(gate)