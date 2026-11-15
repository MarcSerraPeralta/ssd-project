import argparse
import pickle
from pathlib import Path
import stim
import traceback

from qec_util.distance import get_circuit_distance

from surface_sim.layouts import ssd_code
from surface_sim.models import MovableQubitsCircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.small_stellated_dodecahedron_code import gate_to_iterator, log_fold_trans_h_iterator, log_fold_trans_s_iterator, log_fold_trans_hs_iterator, log_fold_trans_swap_r_iterator, log_fold_trans_swap_s_iterator, log_fold_trans_mac1_iterator, log_fold_trans_mac2_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable, LogicalOperation
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.layouts.layout import Layout

from aux import generate_group, generate_dualities, get_correspondences_X_to_Z, get_correspondences_Z_to_X, r, s
from custom_gates import construct_set_h, construct_set_s, construct_set_hs
from interaction_order_5_layers import interaction_order_5_layers

PROB = 0.01

def set_gate(gate: str, index: int, layout: Layout) -> None:
    """
    Sets the given gate for the layout.
    """
    perms = generate_group([r, s])
    dualities = generate_dualities(perms)
    correspondences_X_to_Z = get_correspondences_X_to_Z(dualities)
    correspondences_Z_to_X = get_correspondences_Z_to_X(dualities)

    if gate == "H":
        set_fold_trans = construct_set_h(correspondences_X_to_Z, dualities, index)
    elif gate == "S":
        set_fold_trans = construct_set_s(correspondences_X_to_Z, dualities, index)
    elif gate == "HSH":
        set_fold_trans = construct_set_hs(correspondences_Z_to_X, dualities, index)
    else:
        raise Exception("Unrecognized gate.")
    
    if gate == "S" or gate == "HSH":
        set_fold_trans(layout, "")
    elif gate == "H":
        set_fold_trans(layout)

    

def build_schedule(
        type: str,
        basis: str,
        gate: str,
        index: int,
        layout: Layout,
        gate_to_iterator: dict[str, LogOpCallable]
) -> list[list[LogicalOperation]]:
    """
    Builds a schedule based on the type of experiment, basis, and gate to be tested.
    """
    if type == "init":
        instructions =  [
            (gate_to_iterator[f"R{basis}"], layout),
            (gate_to_iterator["TICK"], layout), 
            (gate_to_iterator["TICK"], layout), 
            (noiseless(gate_to_iterator[f"M{basis}"]), layout)
        ]
        return schedule_from_instructions(instructions)
    if type == "meas":
        instructions = [
            (noiseless(gate_to_iterator[f"R{basis}"]), layout),
            (gate_to_iterator["TICK"], layout), 
            (gate_to_iterator["TICK"], layout), 
            (gate_to_iterator[f"M{basis}"], layout)
        ]
        return schedule_from_instructions(instructions)
    if type != "gate":
        raise Exception("Experiment type not recognized.")

    set_gate(gate, index, layout)
    log_fold_trans_iterator = (log_fold_trans_h_iterator if gate == "H" 
                                    else log_fold_trans_s_iterator if gate == "S" 
                                    else log_fold_trans_hs_iterator if gate == "HSH"
                                    else (lambda: exec('raise Exception("Gate type not recognized.")'))())
    
    instructions = [
        (noiseless(gate_to_iterator[f"R{basis}"]), layout),
        (noiseless(gate_to_iterator["TICK"]), layout),
        (gate_to_iterator["TICK"], layout),
        (noiseless(log_fold_trans_iterator), layout),
        (gate_to_iterator["TICK"], layout),
        (noiseless(gate_to_iterator["TICK"]), layout),
        (noiseless(log_fold_trans_iterator), layout),
        (noiseless(gate_to_iterator[f"M{basis}"]), layout)
    ]
  
    return schedule_from_instructions(instructions)

def is_experiment_fault_tolerant(interaction_order: dict, type: str, basis: str, gate: str, index: int) -> None:
    """
    Verifies if an experiment with the given parameters is fault tolerant.
    """
    layout = ssd_code(interaction_order=interaction_order)
    GATE_TO_ITERATOR = gate_to_iterator.copy()
    schedule = build_schedule(
        type,
        basis,
        gate,
        index,
        layout,
        GATE_TO_ITERATOR
    )

    model = MovableQubitsCircuitNoiseModel(layout.qubit_inds)
    model.setup.set_var_param("prob", PROB)
    detectors = Detectors.from_layouts(layout)
    ssd_circuit = experiment_from_schedule(schedule, model, detectors)

    dem = ssd_circuit.detector_error_model(decompose_errors=False)
    circuit_distance = get_circuit_distance(dem)[0]
    if circuit_distance < 3:
        print(f"type = {type}, basis = {basis}, gate = {gate}, circuit_distance = {circuit_distance}")
        return False
    return True
    


def is_interaction_order_fault_tolerant(interaction_order: dict, types: list, bases: list, gates: list) -> bool:
    """
    Verifies if the given parity check interaction order allows for a fault tolerant implementation of any given gate in any given basis.
    """
    perms = generate_group([r, s])
    dualities = generate_dualities(perms)
    
    is_ft = True
    for type in types:
        if is_ft == False:
            break

        for basis in bases:
            if is_ft == False:
                break

            if type != "gate":
                is_ft = is_experiment_fault_tolerant(interaction_order, type, basis, None, None)
                continue


            for gate in gates:
                if is_ft == False:
                    break

                for index in range(len(dualities)):
                    if is_ft == False:
                        break
                    is_ft = is_experiment_fault_tolerant(interaction_order, type, basis, gate, index)
                    
    return is_ft


if __name__ == "__main__":
    types = ["init", "gate", "meas"]
    bases = ["X", "Z"]
    gates = ["S", "HSH"]

    is_ft = is_interaction_order_fault_tolerant(interaction_order_5_layers, types, bases, gates)
    print(f"is_ft = {is_ft}")

    # folder_path = Path('../schedules/')
    # ft_schedules = Path('new_option/ft_schedules.txt')
    # for file_path in folder_path.glob('*.pickle'):
    #     try:
    #         with open(file_path, 'rb') as f:
    #             interaction_order = pickle.load(f)

    #         is_ft = is_schedule_fault_tolerant(interaction_order, types, bases, gates)         
    #         with open(ft_schedules, 'a') as good:
    #             if is_ft:
    #                 good.write(f"{file_path.name}\n")
    
    #     except Exception as e:
    #         print(f"Failed to process {file_path.name}: {e}")
    #         traceback.print_exc()