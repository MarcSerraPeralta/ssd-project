import argparse
import pickle
from pathlib import Path
import stim
import traceback

from qec_util.distance import get_circuit_distance

from surface_sim.layouts import ssd_code
from surface_sim.models import CircuitNoiseModel, MovableQubitsCircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.small_stellated_dodecahedron_code import gate_to_iterator, log_fold_trans_h_iterator, log_fold_trans_s_iterator, log_fold_trans_swap_r_iterator, log_fold_trans_swap_s_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable, LogicalOperation
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.experiments.small_stellated_dodecahedron_code import repeated_s_like_experiment
from surface_sim.layouts.layout import Layout

from permutations import inverse, compose_permutations, generate_group, get_correspondences, get_qubits_H, get_stabilizers_H, get_qubits_S, get_stabilizers_S, get_S_gates, r, s, tau_0


def construct_set_h(correspondences: dict, permutation: tuple):
    swap_pairs_out = get_qubits_H(permutation)
    map_stabs_H_out = get_stabilizers_H(correspondences, permutation)

    def set_fold_trans_h(layout: Layout) -> None:
        if layout.code != "small_stellated_dodecahedron_code":
            raise ValueError(
                "This function is for small stellated dodecahedron codes, "
                f"but a layout for the code {layout.code} was given."
            )

        data_qubits = layout.data_qubits
        anc_qubits = layout.anc_qubits
        gate_label = "log_fold_trans_h"

        # this dictionaries have been precomputed
        swap_pairs = {
            "D1": "D12",
            "D2": None,
            "D3": "D8",
            "D4": "D16",
            "D5": None,
            "D6": "D26",
            "D7": None,
            "D8": "D3",
            "D9": "D28",
            "D10": "D17",
            "D11": "D25",
            "D12": "D1",
            "D13": "D15",
            "D14": "D22",
            "D15": "D13",
            "D16": "D4",
            "D17": "D10",
            "D18": None,
            "D19": "D27",
            "D20": "D30",
            "D21": "D29",
            "D22": "D14",
            "D23": None,
            "D24": None,
            "D25": "D11",
            "D26": "D6",
            "D27": "D19",
            "D28": "D9",
            "D29": "D21",
            "D30": "D20",
        }
        map_stabs_H = {
            "X1": {"Z11"},
            "X2": {"Z4"},
            "X3": {"Z8"},
            "X4": {"Z10"},
            "X5": {"Z3"},
            "X6": {"Z5"},
            "X7": {"Z2"},
            "X8": {"Z6"},
            "X9": {"Z12"},
            "X10": {"Z7"},
            "X11": {"Z9"},
            "X12": {"Z1"},
            "Z1": {"X12"},
            "Z2": {"X7"},
            "Z3": {"X5"},
            "Z4": {"X2"},
            "Z5": {"X6"},
            "Z6": {"X8"},
            "Z7": {"X10"},
            "Z8": {"X3"},
            "Z9": {"X11"},
            "Z10": {"X4"},
            "Z11": {"X1"},
            "Z12": {"X9"},
        }

        # Store logical gate information to the data qubits
        for qubit in data_qubits:
            layout.set_param(gate_label, qubit, {"local": "H", "swap": swap_pairs[qubit]})

        # Store new stabilizer generators to the ancilla qubits
        for anc_qubit in anc_qubits:
            layout.set_param(
                gate_label,
                anc_qubit,
                {
                    "new_stab_gen": list(map_stabs_H[anc_qubit]),
                    "new_stab_gen_inv": list(map_stabs_H[anc_qubit]),
                },
            )

        return
        # if layout.code != "small_stellated_dodecahedron_code":
        #     raise ValueError(
        #         "This function is for small stellated dodecahedron codes, "
        #         f"but a layout for the code {layout.code} was given."
        #     )

        # data_qubits = layout.data_qubits
        # anc_qubits = layout.anc_qubits
        # gate_label = "log_fold_trans_h"

        # # this dictionaries have been precomputed
        # swap_pairs = swap_pairs_out
        # map_stabs_H = map_stabs_H_out

        # # Store logical gate information to the data qubits
        # for qubit in data_qubits:
        #     layout.set_param(gate_label, qubit, {"local": "H", "swap": swap_pairs[qubit]})

        # # Store new stabilizer generators to the ancilla qubits
        # for anc_qubit in anc_qubits:
        #     layout.set_param(
        #         gate_label,
        #         anc_qubit,
        #         {
        #             "new_stab_gen": list(map_stabs_H[anc_qubit]),
        #             "new_stab_gen_inv": list(map_stabs_H[anc_qubit]),
        #         },
        #     )

        # return
    
    return set_fold_trans_h

def construct_set_s(correspondences: dict, permutation: tuple):
    s_gates_out, s_dag_gates_out = get_S_gates(permutation)
    cz_pairs_out = get_qubits_S(permutation)
    map_stabs_S_out = get_stabilizers_S(correspondences, permutation)

    def set_fold_trans_s(layout: Layout) -> None:
        # if layout.code != "small_stellated_dodecahedron_code":
        #     raise ValueError(
        #         "This function is for small stellated dodecahedron codes, "
        #         f"but a layout for the code {layout.code} was given."
        #     )

        # data_qubits = layout.data_qubits
        # anc_qubits = layout.anc_qubits
        # gate_label = "log_fold_trans_s"

        # # this dictionaries have been precomputed
        # s_gates = {"D2", "D7", "D24"}
        # s_dag_gates = {"D23", "D5", "D18"}
        # cz_pairs = {
        #     "D21": "D29",
        #     "D6": "D26",
        #     "D22": "D14",
        #     "D1": "D12",
        #     "D4": "D16",
        #     "D20": "D30",
        #     "D9": "D28",
        #     "D10": "D17",
        #     "D19": "D27",
        #     "D15": "D13",
        #     "D25": "D11",
        #     "D3": "D8",
        #     "D29": "D21",
        #     "D26": "D6",
        #     "D14": "D22",
        #     "D12": "D1",
        #     "D16": "D4",
        #     "D30": "D20",
        #     "D28": "D9",
        #     "D17": "D10",
        #     "D27": "D19",
        #     "D13": "D15",
        #     "D11": "D25",
        #     "D8": "D3",
        # }
        # map_stabs_S = {
        #     "X1": {"Z11", "X1"},
        #     "X2": {"X2", "Z4"},
        #     "X3": {"X3", "Z8"},
        #     "X4": {"Z10", "X4"},
        #     "X5": {"X5", "Z3"},
        #     "X6": {"Z5", "X6"},
        #     "X7": {"X7", "Z2"},
        #     "X8": {"X8", "Z6"},
        #     "X9": {"X9", "Z12"},
        #     "X10": {"Z7", "X10"},
        #     "X11": {"X11", "Z9"},
        #     "X12": {"X12", "Z1"},
        #     "Z1": {"Z1"},
        #     "Z2": {"Z2"},
        #     "Z3": {"Z3"},
        #     "Z4": {"Z4"},
        #     "Z5": {"Z5"},
        #     "Z6": {"Z6"},
        #     "Z7": {"Z7"},
        #     "Z8": {"Z8"},
        #     "Z9": {"Z9"},
        #     "Z10": {"Z10"},
        #     "Z11": {"Z11"},
        #     "Z12": {"Z12"},
        # }

        # s_gates = {'D22', 'D2', 'D14'}
        # s_dag_gates = {'D16', 'D4', 'D23'}
        # cz_pairs = {'D1': {'D27'}, 'D3': {'D30'}, 'D5': {'D18'}, 'D6': {'D13'}, 'D7': {'D24'}, 'D8': {'D20'}, 'D9': {'D11'}, 'D10': {'D21'}, 'D11': {'D9'}, 'D12': {'D19'}, 'D13': {'D6'}, 'D15': {'D26'}, 'D17': {'D29'}, 'D18': {'D5'}, 'D19': {'D12'}, 'D20': {'D8'}, 'D21': {'D10'}, 'D24': {'D7'}, 'D25': {'D28'}, 'D26': {'D15'}, 'D27': {'D1'}, 'D28': {'D25'}, 'D29': {'D17'}, 'D30': {'D3'}}
        # map_stabs_S = {'X1': {'X1', 'Z3'}, 'X2': {'Z7', 'X2'}, 'X3': {'X3', 'Z9'}, 'X4': {'X4', 'Z2'}, 'X5': {'X5', 'Z11'}, 'X6': {'Z1', 'X6'}, 'X7': {'X7', 'Z10'}, 'X8': {'X8', 'Z12'}, 'X9': {'X9', 'Z6'}, 'X10': {'Z4', 'X10'}, 'X11': {'X11', 'Z8'}, 'X12': {'X12', 'Z5'}, 'Z1': {'Z1'}, 'Z2': {'Z2'}, 'Z3': {'Z3'}, 'Z4': {'Z4'}, 'Z5': {'Z5'}, 'Z6': {'Z6'}, 'Z7': {'Z7'}, 'Z8': {'Z8'}, 'Z9': {'Z9'}, 'Z10': {'Z10'}, 'Z11': {'Z11'}, 'Z12': {'Z12'}}


        # # Store logical gate information to the data qubits
        # for qubit in data_qubits:
        #     gates: dict[str, str | None] = {"local": None, "cz": None}
        #     if qubit in s_gates:
        #         gates["local"] = "S"
        #     if qubit in s_dag_gates:
        #         gates["local"] = "S_DAG"
        #     if qubit in cz_pairs:
        #         gates["cz"] = cz_pairs[qubit]
        #     layout.set_param(gate_label, qubit, gates)

        # # Store new stabilizer generators to the ancilla qubits
        # for anc_qubit in anc_qubits:
        #     layout.set_param(
        #         gate_label,
        #         anc_qubit,
        #         {
        #             "new_stab_gen": list(map_stabs_S[anc_qubit]),
        #             "new_stab_gen_inv": list(map_stabs_S[anc_qubit]),
        #         },
        #     )

        # return




        if layout.code != "small_stellated_dodecahedron_code":
            raise ValueError(
                "This function is for small stellated dodecahedron codes, "
                f"but a layout for the code {layout.code} was given."
            )

        data_qubits = layout.data_qubits
        anc_qubits = layout.anc_qubits
        gate_label = "log_fold_trans_s"

        # this dictionaries have been precomputed
        s_gates, s_dag_gates = s_gates_out, s_dag_gates_out
        cz_pairs = cz_pairs_out
        map_stabs_S = map_stabs_S_out
        # print(s_gates)
        # print(s_dag_gates)
        # print(cz_pairs)
        # print(map_stabs_S)

        # Store logical gate information to the data qubits
        for qubit in data_qubits:
            gates: dict[str, str | None] = {"local": None, "cz": None}
            if qubit in s_gates:
                gates["local"] = "S"
            if qubit in s_dag_gates:
                gates["local"] = "S_DAG"
            if qubit in cz_pairs:
                gates["cz"] = cz_pairs[qubit]
            layout.set_param(gate_label, qubit, gates)

        # Store new stabilizer generators to the ancilla qubits
        for anc_qubit in anc_qubits:
            layout.set_param(
                gate_label,
                anc_qubit,
                {
                    "new_stab_gen": list(map_stabs_S[anc_qubit]),
                    "new_stab_gen_inv": list(map_stabs_S[anc_qubit]),
                },
            )

        return
    return set_fold_trans_s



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
    generators = [r, s]
    group = generate_group(generators)
    correspondences = get_correspondences(group)

    PROB = 0.01

    types = ["gate"]
    bases = ["X", "Z"]
    gates = ["S", "H"]

    folder_path = Path('schedules/')
    checked_schedules =  "fast/checked_schedules.txt"
    good_schedules = "fast/good_schedules.txt"

    with open('slow/good_schedules.txt', 'r') as f:
        good_schedules_slow = [line.strip() for line in f]
    # print(good_schedules_slow)

    for file_path in folder_path.glob('*.pickle'):
        if file_path.name not in good_schedules_slow:
            continue
        is_good = True
        try:
            with open(file_path, 'rb') as f:
                interaction_order = pickle.load(f)
                # layout = ssd_code(interaction_order=interaction_order)

                # model = MovableQubitsCircuitNoiseModel(layout.qubit_inds)
                # model.setup.set_var_param("prob", PROB)

                # detectors = Detectors.from_layouts(layout)

                for type in types:
                    if is_good == False:
                        break
                    for basis in bases:
                        if is_good == False:
                            break
                        for gate in gates:
                            if is_good == False:
                                break
                            checked = set()
                            for permutation in group:
                                tau_i = compose_permutations(inverse(permutation), compose_permutations(tau_0, permutation))
                                if tau_i in checked:
                                    continue
                                checked.add(tau_i)

                                layout = ssd_code(interaction_order=interaction_order)

                                model = MovableQubitsCircuitNoiseModel(layout.qubit_inds)
                                model.setup.set_var_param("prob", PROB)

                                detectors = Detectors.from_layouts(layout)

                                if gate == "H":
                                    set_fold_trans = construct_set_h(correspondences, permutation)
                                elif gate == "S":
                                    set_fold_trans = construct_set_s(correspondences, permutation)
                                else:
                                    raise Exception("smth has gone really wrong")
                                # print(f"now dealing with type {type} basis {basis} gate {gate}")
                                set_fold_trans(layout)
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

                                # print(ssd_circuit)

                                circuit_distance = get_circuit_distance(dem)[0]
                                # print(f"THE CIRCUIT DISTANCE IS: {circuit_distance}")
                                if circuit_distance < 3:
                                    is_good = False
                                    # print(f"now dealing with type {type} basis {basis} gate {gate}")
                                    # print(f"THE CIRCUIT DISTANCE IS: {circuit_distance}")
                                    break



            # print(f"IS IT GOOD? {is_good}")
            with open(checked_schedules, 'a') as checked:
                checked.write(f"{file_path.name}\n")
            with open(good_schedules, 'a') as good:
                if is_good:
                    good.write(f"{file_path.name}\n")
    
        except Exception as e:
            print(f"Failed to process {file_path.name}: {e}")
            traceback.print_exc()






















def add_metacheck(circuit):
    new_circuit = stim.Circuit()
    added_metacheck = False

    for instruction in circuit:
        if instruction.name == "DETECTOR" and added_metacheck == False:
            new_circuit.append("DETECTOR", [stim.target_rec(-i) for i in range(1, 13)])
            new_circuit.append("DETECTOR", [stim.target_rec(-i) for i in range(13, 25)])
            added_metacheck = True
        new_circuit.append(instruction)
            
    return new_circuit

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