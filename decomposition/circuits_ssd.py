import sys
import pickle
from pathlib import Path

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

from results.min_decomposition_ssd import decompositions_ssd as gates


file_path = "depth6_id334_ft-True.pickle"
with open(file_path, 'rb') as f:
    INTERACTION_ORDER = pickle.load(f)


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

def build_circuit(gate_index: int, prob: float):
    layout = ssd_code(interaction_order=INTERACTION_ORDER)

    model = MovableQubitsCircuitNoiseModel(layout.qubit_inds)
    model.setup.set_var_param("prob", prob)

    detectors = Detectors.from_layouts(layout)

    GATE_TO_ITERATOR = gate_to_iterator.copy()
    # schedule = build_schedule(layout, GATE_TO_ITERATOR, gates[gate_index])
    schedule = build_schedule(layout, gate_to_iterator, [10])

    ssd_circuit = experiment_from_schedule(schedule, model, detectors)
    diagram = ssd_circuit.diagram("timeslice-svg")
    with open("ssd_timeslice_diagram.svg", "w") as f:
        f.write(str(diagram))
    with open(f"ssd_circuit_test.txt", "a") as file:
        file.write(str(ssd_circuit))
    # with open(f"circuits/ssd/gate_{gate_index}_prob_{prob}.txt", "a") as file:
    #     file.write(str(ssd_circuit))


if __name__ == "__main__":
    build_circuit(-1, 0.0001)
    # probs = [0.000001, 0.000005, 0.00001, 0.00005, 0.0001, 0.0005, 0.001]
    # for i in range(len(gates)):
    #     for prob in probs:
    #         build_circuit(i, prob)
