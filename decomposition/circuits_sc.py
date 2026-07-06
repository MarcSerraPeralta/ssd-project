from surface_sim.layouts import unrot_surface_codes
from surface_sim.models import MovableQubitsCircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.unrot_surface_code_css import gate_to_iterator, log_fold_trans_h_iterator, log_fold_trans_s_iterator, log_trans_cz_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.layouts.layout import Layout

from results.min_decomposition_sc import decompositions_sc as gates

cz_pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
swap_pairs = [(0, 1), (1, 2), (2, 3)]


def build_schedule(layouts: Layout, gate_to_iterator: dict[str, LogOpCallable], fold_trans_gate_indices: list):
    instructions = []

    for layout in layouts:
        instructions += [(noiseless(gate_to_iterator[f"RZ"]), layout)]
    for layout in layouts:
        instructions += [
            (noiseless(gate_to_iterator["TICK"]), layout), 
        ]
    for layout in layouts:
        instructions += [
            (noiseless(gate_to_iterator["TICK"]), layout), 
        ]
    

    for index in fold_trans_gate_indices:
        if index < 5:
            instructions += [
                (noiseless(log_fold_trans_h_iterator), layouts[index - 1]),
            ]
        elif index < 9:
            instructions += [
                (log_fold_trans_s_iterator, layouts[index - 5])
            ]
            for layout in layouts:
                instructions += [
                    (gate_to_iterator["TICK"], layout)
                ]
        elif index < 15:
            instructions += [
                (log_trans_cz_iterator, layouts[cz_pairs[index - 9][0]], layouts[cz_pairs[index - 9][1]])
            ]
            for layout in layouts:
                instructions += [
                    (gate_to_iterator["TICK"], layout)
                ]
        elif index < 18:
            instructions += [
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
                (noiseless(log_trans_cz_iterator), layouts[swap_pairs[index - 15][0]], layouts[swap_pairs[index - 15][1]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][0]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
                (noiseless(log_trans_cz_iterator), layouts[swap_pairs[index - 15][1]], layouts[swap_pairs[index - 15][0]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][0]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
                (noiseless(log_trans_cz_iterator), layouts[swap_pairs[index - 15][0]], layouts[swap_pairs[index - 15][1]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
            ]


    for index in reversed(fold_trans_gate_indices):
        if index < 5:
            instructions += [
                (noiseless(log_fold_trans_h_iterator), layouts[index - 1]),
            ]
        elif index < 9:
            instructions += [
                (noiseless(log_fold_trans_s_iterator), layouts[index - 5]), 
            ]
            for layout in layouts:
                instructions += [
                    (noiseless(gate_to_iterator["TICK"]), layout), 
                ]
        elif index < 15:
            instructions += [
                (noiseless(log_trans_cz_iterator), layouts[cz_pairs[index - 9][0]], layouts[cz_pairs[index - 9][1]])
            ]
            for layout in layouts:
                instructions += [
                    (noiseless(gate_to_iterator["TICK"]), layout), 
                ]
        elif index < 18:
            instructions += [
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
                (noiseless(log_trans_cz_iterator), layouts[swap_pairs[index - 15][0]], layouts[swap_pairs[index - 15][1]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][0]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
                (noiseless(log_trans_cz_iterator), layouts[swap_pairs[index - 15][1]], layouts[swap_pairs[index - 15][0]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][0]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
                (noiseless(log_trans_cz_iterator), layouts[swap_pairs[index - 15][0]], layouts[swap_pairs[index - 15][1]]),
                (noiseless(log_fold_trans_h_iterator), layout[swap_pairs[index - 15][1]]),
            ]


    for layout in layouts:
        instructions += [
            (noiseless(gate_to_iterator["TICK"]), layout), 
        ]
    for layout in layouts:
        instructions += [
            (noiseless(gate_to_iterator["TICK"]), layout), 
        ]
    for layout in layouts:
        instructions += [(noiseless(gate_to_iterator[f"MZ"]), layout)]

    return schedule_from_instructions(instructions)

def build_circuit(gate_index: int, prob: float):
    layouts = unrot_surface_codes(num_layouts=4, distance=3)

    model = MovableQubitsCircuitNoiseModel.from_layouts(*layouts)
    model.setup.set_var_param("prob", prob)

    detectors = Detectors.from_layouts(*layouts)

    GATE_TO_ITERATOR = gate_to_iterator.copy()
    # schedule = build_schedule(layouts, GATE_TO_ITERATOR, gates[gate_index])
    schedule = build_schedule(layouts, gate_to_iterator, [6])

    sc_circuit = experiment_from_schedule(schedule, model, detectors)
    with open("circuit_aux.txt", "w") as file:
        file.write(str(sc_circuit))
    # with open(f"circuits/sc2/gate_{gate_index}_prob_{prob}.txt", "w") as file:
    #     file.write(str(sc_circuit))


if __name__ == "__main__":
    probs = [0.000001, 0.000005, 0.00001, 0.00005, 0.0001, 0.0005, 0.001]
    # for i in range(728, len(gates)):
    #     for prob in probs:
            # build_circuit(i, prob)
    build_circuit(10, 0.0005)
