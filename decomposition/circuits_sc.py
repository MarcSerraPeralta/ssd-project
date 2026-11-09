from surface_sim.layouts import unrot_surface_codes
from surface_sim.models import MovableQubitsCircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.unrot_surface_code_css import gate_to_iterator, log_fold_trans_h_iterator, log_fold_trans_h1_iterator, log_fold_trans_h2_iterator, log_fold_trans_s_iterator, log_trans_cnot_iterator, log_trans_cz_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable
from surface_sim.circuit_blocks.util import qec_round_iterator_cnots
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.layouts.layout import Layout

from qec_util.distance import get_circuit_distance
# from surface_sim.log_gates.unrot_surface_code_css import set_fold_trans_h1, set_fold_trans_h2

from results.min_decomposition_sc import decompositions_sc as gates

cz_pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
swap_pairs = [(0, 1), (1, 2), (2, 3)]


def build_schedule(layouts: Layout, gate_to_iterator: dict[str, LogOpCallable], fold_trans_gate_indices: list):
    instructions = []

    for layout in layouts:
        instructions += [(noiseless(gate_to_iterator[f"RZ"]), layout)]
    instructions += [(noiseless(gate_to_iterator["TICK"]), layouts[0]), (noiseless(gate_to_iterator["TICK"]), layouts[0])]


    for index in fold_trans_gate_indices:
        if index < 5:
            instructions += [
                (log_fold_trans_h_iterator, layouts[index - 1]),
            ]
            # for i in range(4):
            #     if i + 1 != index: 
            #         instructions += [
            #             (noiseless(gate_to_iterator["I"]), layouts[i])
            #         ]
        
        elif index < 9:
            instructions += [
                (log_fold_trans_s_iterator, layouts[index - 5])
            ]
            instructions += [(gate_to_iterator["TICK"], layouts[0])]
        
        elif index < 15:
            instructions += [
                (log_trans_cz_iterator, layouts[cz_pairs[index - 9][0]], layouts[cz_pairs[index - 9][1]])
            ]
            instructions += [(gate_to_iterator["TICK"], layouts[0])]

        elif index < 18:
            layout0 = layouts[swap_pairs[index - 15][0]]
            layout1 = layouts[swap_pairs[index - 15][1]]
            layouts[swap_pairs[index - 15][0]] = layout1
            layouts[swap_pairs[index - 15][1]] = layout0


    for index in reversed(fold_trans_gate_indices):
        if index < 5:
            instructions += [
                (noiseless(log_fold_trans_h_iterator), layouts[index - 1]),
            ]
            for i in range(4):
                if i + 1 != index:
                    instructions += [
                        (noiseless(gate_to_iterator["I"]), layouts[i])
                    ]
        
        elif index < 9:
            instructions += [
                (noiseless(log_fold_trans_s_iterator), layouts[index - 5]), 
            ]
            for i in range(4):
                if i + 5 != index:
                    instructions += [
                        (noiseless(gate_to_iterator["I"]), layouts[i])
                    ]
            instructions += [(noiseless(gate_to_iterator["TICK"]), layouts[0])]
        
        elif index < 15:
            instructions += [
                (noiseless(log_trans_cz_iterator), layouts[cz_pairs[index - 9][0]], layouts[cz_pairs[index - 9][1]])
            ]
            for i in range(4):
                if i != cz_pairs[index - 9][0] and i != cz_pairs[index - 9][1]:
                    instructions += [
                        (noiseless(gate_to_iterator["I"]), layouts[i])
                    ]
            instructions += [(noiseless(gate_to_iterator["TICK"]), layouts[0])]
        
        elif index < 18:
            layout0 = layouts[swap_pairs[index - 15][0]]
            layout1 = layouts[swap_pairs[index - 15][1]]
            layouts[swap_pairs[index - 15][0]] = layout1
            layouts[swap_pairs[index - 15][1]] = layout0


    instructions += [(noiseless(gate_to_iterator["TICK"]), layouts[0]), (noiseless(gate_to_iterator["TICK"]), layouts[0])]
    for layout in layouts:
        instructions += [(noiseless(gate_to_iterator[f"MZ"]), layout)]

    return schedule_from_instructions(instructions)

def build_circuit(gate_index: int, prob: float):
    layouts = unrot_surface_codes(num_layouts=4, distance=3)

    model = MovableQubitsCircuitNoiseModel.from_layouts(*layouts)
    model.setup.set_var_param("prob", prob)

    detectors = Detectors.from_layouts(*layouts)

    GATE_TO_ITERATOR = gate_to_iterator.copy()
    GATE_TO_ITERATOR["TICK"] = qec_round_iterator_cnots
    schedule = build_schedule(layouts, GATE_TO_ITERATOR, gates[gate_index])
    # schedule = build_schedule(layouts, GATE_TO_ITERATOR, [1])

    sc_circuit = experiment_from_schedule(schedule, model, detectors)

    # with open("circuit_aux.txt", "w") as file:
    #     file.write(str(sc_circuit))
    
    # diagram = sc_circuit.diagram("timeslice-svg")
    # with open("timeslice_diagram.svg", "w") as f:
    #     f.write(str(diagram))

    with open(f"circuits/sc/gate_{gate_index}_prob_{prob}.txt", "w") as file:
        file.write(str(sc_circuit))

def calculate_circuit_distance(gate: list) -> int:
    layouts = unrot_surface_codes(num_layouts=4, distance=3)

    model = MovableQubitsCircuitNoiseModel.from_layouts(*layouts)
    model.setup.set_var_param("prob", 0.001)

    detectors = Detectors.from_layouts(*layouts)

    GATE_TO_ITERATOR = gate_to_iterator.copy()
    GATE_TO_ITERATOR["TICK"] = qec_round_iterator_cnots
    schedule = build_schedule(layouts, GATE_TO_ITERATOR, gate)

    sc_circuit = experiment_from_schedule(schedule, model, detectors)

    diagram = sc_circuit.diagram("timeslice-svg")
    with open("timeslice_diagram.svg", "w") as f:
        f.write(str(diagram))
        print("the diagram is printed")

    dem = sc_circuit.detector_error_model(decompose_errors=False)

    return get_circuit_distance(dem)[0]

# ADD ONE MORE NOISY QEC BEFORE
def verify_fault_tolerance():
    ft_gates = [
        [1, 5], [2, 6], [3, 7], [4, 8],
        [1, 9], [2, 9], [1, 2, 9],
        [1, 10], [3, 10], [1, 3, 10],
        [1, 11], [4, 11], [1, 4, 11],
        [2, 12], [3, 12], [2, 3, 12],
        [2, 13], [4, 13], [2, 4, 13],
        [3, 14], [4, 14], [3, 4, 14]
    ]
    for gate in ft_gates:
        circuit_distance = calculate_circuit_distance(gate)
        print(f"circuit_distance = {circuit_distance}")
        if circuit_distance != 3:
            print(f"----------------------------------- BAD CIRCUIT DISTANCE --------------------------------------")


if __name__ == "__main__":
    probs = [0.000001, 0.000005, 0.00001, 0.00005, 0.0001, 0.0005, 0.001]

    verify_fault_tolerance()
    # for i in range(len(gates)):
    #     for prob in probs:
    #         build_circuit(i, prob)
    # build_circuit(10, 0.0005)

