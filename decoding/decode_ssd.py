import stim
import pymatching
import matplotlib.pyplot as plt
import numpy as np
import argparse
from stimbposd import BPOSD
import time


from qec_util.distance import get_circuit_distance

from surface_sim.layouts import ssd_code
from surface_sim.models import CircuitNoiseModel
from surface_sim import Detectors
from surface_sim.experiments.small_stellated_dodecahedron_code import memory_experiment, repeated_h_like_experiment, repeated_s_like_experiment

parser = argparse.ArgumentParser()

parser.add_argument("--memory_type", type=str, default='z')
parser.add_argument("--rounds", type=int, default=25)
parser.add_argument("--decoder", type=str, default="bp_osd")
args = parser.parse_args()

layout = ssd_code()
model = CircuitNoiseModel(layout.qubit_inds)

DATA_INIT = {q: 0 for q in layout.data_qubits}
ROT_BASIS = True if args.memory_type == 'x' else False 
MEAS_RESET = True
DECODER = args.decoder


num_rounds = 10
P = [0.0005, 0.0001]
shot_cnt = [50000, 100000]
for index in range(len(P)):
    start_time = time.time()

    detectors = Detectors.from_layouts(layout)
    model.setup.set_var_param("prob", P[index])
    ssd_circuit = memory_experiment(
        model,
        layout,
        detectors,
        num_rounds=num_rounds,
        data_init=DATA_INIT,
        rot_basis=ROT_BASIS,
        anc_reset=MEAS_RESET,
    )

    sampler = ssd_circuit.compile_detector_sampler()
    detectors, observables = sampler.sample(
        shots=shot_cnt[index],
        separate_observables=True
    )

    dem = ssd_circuit.detector_error_model(decompose_errors=False)
    # print(get_circuit_distance(dem))
    if DECODER == "matching":
        decoder = pymatching.Matching.from_detector_error_model(dem)
    elif DECODER == "bp_osd":
        decoder = BPOSD(model=dem, max_bp_iters=10000, bp_method="min_sum", osd_order=20, osd_method="osd_cs") 
    else: 
        raise Exception("not supported yet")

    predicted = decoder.decode_batch(detectors)
    # print(f"len(predictied) = {len(predicted)}")
    cnt = 0
    for i in range(len(predicted)):
        logical_errors = predicted[i] ^ observables[i]
        if 1 in logical_errors[:4]:
            cnt += 1
    p_l = cnt / len(predicted)
    p_l_err = np.sqrt(p_l * (1 - p_l) / len(predicted))

    end_time = time.time()
    with open("time_ssd_mem_exp.txt", "a") as file:
        file.write(f"physical_err = {P[index]}, shot_cnt = {shot_cnt[index]} -> it took {end_time - start_time}\n logical error = {p_l}, error bar = {p_l_err} \n \n")
    