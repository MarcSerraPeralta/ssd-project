import argparse
import pickle
from pathlib import Path

from qec_util.distance import get_circuit_distance

from surface_sim.layouts import ssd_code
from surface_sim.models import CircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.small_stellated_dodecahedron_code import gate_to_iterator, log_fold_trans_h_iterator, log_fold_trans_s_iterator, log_fold_trans_swap_r_iterator, log_fold_trans_swap_s_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable, LogicalOperation
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.layouts.layout import Layout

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
            (log_fold_trans_iterator, layout),
            (gate_to_iterator["TICK"], layout),
            (noiseless(log_fold_trans_iterator), layout),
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
            (noiseless(log_fold_trans_iterator), layout),
            (gate_to_iterator["TICK"], layout),
            (log_fold_trans_iterator, layout),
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--type", type=str, default="gate")
    parser.add_argument("--basis", type=str, default="Z")
    parser.add_argument("--gate", type=str, default="H")
    args = parser.parse_args()

    TYPE = args.type
    BASIS = args.basis
    GATE = args.gate
    PROB = 0.01

    types = ["init", "gate", "meas"]
    bases = ["Z", "X"]
    gates = ["H", "S", "AB", "BC"]

    folder_path = Path('schedules/')
    checked_schedules = "checked_schedules.txt"
    good_schedules = "good_schedules.txt"
    for file_path in folder_path.glob('*.pickle'):
        is_good = True
        try:
            with open(file_path, 'rb') as f:
                interaction_order = pickle.load(f)
                layout = ssd_code(interaction_order=interaction_order)

                for type in types:
                    for basis in bases:
                        for gate in gates:
                            GATE_TO_ITERATOR = gate_to_iterator.copy()
                            schedule = build_schedule(
                                type,
                                basis,
                                gate,
                                layout,
                                GATE_TO_ITERATOR
                            )

                            model = CircuitNoiseModel(layout.qubit_inds)
                            model.setup.set_var_param("prob", PROB)

                            detectors = Detectors.from_layouts(layout)

                            ssd_circuit = experiment_from_schedule(schedule, model, detectors)
                            dem = ssd_circuit.detector_error_model(decompose_errors=False)

                            # if get_circuit_distance(dem) < 3:
                            #     is_good = False
                            #     break

                            print(ssd_circuit)

                break

            with open(checked_schedules, 'a') as checked:
                checked.write(f"{file_path.name}\n")
            with open(good_schedules, 'a') as good:
                if is_good:
                    good.write(f"{file_path.name}\n")
                
            print(f"Processed and logged: {file_path.name}")
    
        except Exception as e:
            print(f"Failed to process {file_path.name}: {e}")
