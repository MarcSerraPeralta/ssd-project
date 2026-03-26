# import os
# import gurobipy as gp

# # 1. Check if the environment variable is set
# print(f"GRB_LICENSE_FILE: {os.environ.get('GRB_LICENSE_FILE', 'Not Set')}")

# # 2. Try to force a license check
# try:
#     with gp.Env(empty=True) as env:
#         env.setParam('OutputFlag', 0)
#         env.start()
#         print("✅ Success: Gurobi license is valid.")
# except gp.GurobiError as e:
#     print(f"❌ Gurobi License Error: {e}")



import argparse
import pickle
from pathlib import Path

from qec_util.distance import get_circuit_distance

from surface_sim.layouts import ssd_code
from surface_sim.models import CircuitNoiseModel, MovableQubitsCircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.small_stellated_dodecahedron_code import gate_to_iterator, log_fold_trans_h_iterator, log_fold_trans_s_iterator, log_fold_trans_swap_r_iterator, log_fold_trans_swap_s_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable, LogicalOperation
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.experiments.small_stellated_dodecahedron_code import repeated_s_like_experiment
from surface_sim.layouts.layout import Layout

ft_circuits = [
    "depth6_id0_ft-True.pickle",
    "depth6_id109_ft-True.pickle",
    "depth6_id11_ft-True.pickle",
    "depth6_id124_ft-True.pickle",
    "depth6_id127_ft-True.pickle",
    "depth6_id132_ft-True.pickle",
    "depth6_id138_ft-True.pickle",
    "depth6_id140_ft-True.pickle",
    "depth6_id143_ft-True.pickle",
    "depth6_id164_ft-True.pickle",
    "depth6_id182_ft-True.pickle",
    "depth6_id184_ft-True.pickle",
    "depth6_id198_ft-True.pickle",
    "depth6_id203_ft-True.pickle",
    "depth6_id209_ft-True.pickle",
    "depth6_id217_ft-True.pickle",
    "depth6_id222_ft-True.pickle",
    "depth6_id224_ft-True.pickle",
    "depth6_id226_ft-True.pickle",
    "depth6_id228_ft-True.pickle",
    "depth6_id230_ft-True.pickle",
    "depth6_id237_ft-True.pickle",
    "depth6_id251_ft-True.pickle",
    "depth6_id256_ft-True.pickle",
    "depth6_id260_ft-True.pickle",
    "depth6_id26_ft-True.pickle",
    "depth6_id28_ft-True.pickle",
    "depth6_id51_ft-True.pickle",
    "depth6_id58_ft-True.pickle",
    "depth6_id62_ft-True.pickle",
    "depth6_id6_ft-True.pickle",
    "depth6_id78_ft-True.pickle",
    "depth6_id84_ft-True.pickle",
    "depth6_id86_ft-True.pickle",
    "depth6_id91_ft-True.pickle"
]




def build_schedule(
        type: str,
        basis: str,
        gate: str,
        layout: Layout,
        gate_to_iterator: dict[str, LogOpCallable]
) -> list[list[LogicalOperation]]:
    log_fold_trans_iterator = (log_fold_trans_h_iterator if gate == "H" 
                               else log_fold_trans_s_iterator if gate == "S" 
                               else log_fold_trans_swap_r_iterator if gate == "AB"
                               else log_fold_trans_swap_s_iterator if gate == "BC"
                               else (lambda: exec('raise Exception("Gate type not recognized.")'))())
    if type == "init":
        instructions =  [
            (gate_to_iterator[f"R{basis}"], layout),
            (gate_to_iterator["TICK"], layout), 
            (gate_to_iterator["TICK"], layout), 
            (noiseless(gate_to_iterator[f"M{basis}"]), layout)
        ]
    elif type == "gate":
        instructions = [
            (noiseless(gate_to_iterator[f"R{basis}"]), layout),
            (noiseless(gate_to_iterator["TICK"]), layout),
            (gate_to_iterator["TICK"], layout),
            (log_fold_trans_iterator, layout),
            (gate_to_iterator["TICK"], layout),
            (noiseless(gate_to_iterator["TICK"]), layout),
            (noiseless(log_fold_trans_iterator), layout),
            (noiseless(gate_to_iterator[f"M{basis}"]), layout)
        ]
    elif type == "meas":
        instructions = [
            (noiseless(gate_to_iterator[f"R{basis}"]), layout),
            (gate_to_iterator["TICK"], layout), 
            (gate_to_iterator["TICK"], layout), 
            (gate_to_iterator[f"M{basis}"], layout)
        ]
    else:
        raise Exception("Experiment type not recognized.")
    
    # clean_L = [
    #     tuple(item.__name__ if callable(item) else item for item in t)
    #         for t in instructions
    # ]
    # for item in clean_L:
    #     print(item)

    return schedule_from_instructions(instructions)




if __name__ == "__main__":
    PROB = 0.01

    types = ["init", "gate", "meas"]
    bases = ["X", "Z"]
    gates = ["S", "H", "AB", "BC"]

    folder_path = Path('schedules/')
    checked_schedules =  "fast/checked_schedules.txt"
    good_schedules = "fast/good_schedules.txt"

    with open('slow/good_schedules.txt', 'r') as f:
        good_schedules_slow = [line.strip() for line in f]
    print(good_schedules_slow)

    for file_path in folder_path.glob('*.pickle'):
        if file_path.name not in good_schedules_slow:
            continue
        is_good = True
        try:
            with open(file_path, 'rb') as f:
                interaction_order = pickle.load(f)
                layout = ssd_code(interaction_order=interaction_order)

                model = MovableQubitsCircuitNoiseModel(layout.qubit_inds)
                model.setup.set_var_param("prob", PROB)

                detectors = Detectors.from_layouts(layout)

                for type in types:
                    if is_good == False:
                        break
                    for basis in bases:
                        if is_good == False:
                            break
                        for gate in gates:
                            # print(f"now dealing with type {type} basis {basis} gate {gate}")
                            GATE_TO_ITERATOR = gate_to_iterator.copy()
                            schedule = build_schedule(
                                type,
                                basis,
                                gate,
                                layout,
                                GATE_TO_ITERATOR
                            )

                            ssd_circuit = experiment_from_schedule(schedule, model, detectors)
                            dem = ssd_circuit.detector_error_model(decompose_errors=False)

                            circuit_distance = get_circuit_distance(dem)[0]
                            # print(f"THE CIRCUIT DISTANCE IS: {circuit_distance}")
                            if circuit_distance < 3:
                                is_good = False
                                # print(f"now dealing with type {type} basis {basis} gate {gate}")
                                # print(f"THE CIRCUIT DISTANCE IS: {circuit_distance}")
                                break

                            # print(ssd_circuit)

            # print(f"IS IT GOOD? {is_good}")
            with open(checked_schedules, 'a') as checked:
                checked.write(f"{file_path.name}\n")
            with open(good_schedules, 'a') as good:
                if is_good:
                    good.write(f"{file_path.name}\n")
            if is_good and file_path.name not in ft_circuits:
                print(f"this file is good but not in the ft_circuits! {file_path.name}")
    
        except Exception as e:
            print(f"Failed to process {file_path.name}: {e}")
