import pickle
import pymatching
from stimbposd import BPOSD
import time

from surface_sim.layouts import ssd_code
from surface_sim.models import MovableQubitsCircuitNoiseModel
from surface_sim import Detectors
from surface_sim.circuit_blocks.small_stellated_dodecahedron_code import gate_to_iterator
from surface_sim.circuit_blocks.decorators import noiseless, LogOpCallable
from surface_sim.experiments.arbitrary_experiment import schedule_from_instructions, experiment_from_schedule
from surface_sim.layouts.layout import Layout



file_path = "depth6_id334_ft-True.pickle"
with open(file_path, 'rb') as f:
    INTERACTION_ORDER = pickle.load(f)

PROB = 0.001

SHOT_CNT = 10000

DECODER = "bp_osd"

CONFIDENCE = 0.99


def build_schedule(layout: Layout, gate_to_iterator: dict[str, LogOpCallable], num_rounds: int):
    instructions =  [
        (noiseless(gate_to_iterator[f"RZ"]), layout),
        (noiseless(gate_to_iterator["TICK"]), layout), 
        (noiseless(gate_to_iterator["TICK"]), layout), 
    ] 

    for _ in range(num_rounds):
        instructions += [(gate_to_iterator["TICK"], layout)]

    for _ in range(num_rounds):
        instructions += [(noiseless(gate_to_iterator["TICK"]), layout)]

    instructions += [   
        (noiseless(gate_to_iterator["TICK"]), layout),
        (noiseless(gate_to_iterator[f"MZ"]), layout)
    ]

    return schedule_from_instructions(instructions)



def simulate_log_op(num_rounds: int):
    layout = ssd_code(interaction_order=INTERACTION_ORDER)

    model = MovableQubitsCircuitNoiseModel(layout.qubit_inds)
    model.setup.set_var_param("prob", PROB)

    detectors = Detectors.from_layouts(layout)

    GATE_TO_ITERATOR = gate_to_iterator.copy()
    schedule = build_schedule(layout, GATE_TO_ITERATOR, num_rounds)
    
    start_time = time.time()
    ssd_circuit = experiment_from_schedule(schedule, model, detectors)
    sampler = ssd_circuit.compile_detector_sampler()
    detectors, observables = sampler.sample(
        shots=SHOT_CNT,
        separate_observables=True
    )

    dem = ssd_circuit.detector_error_model(decompose_errors=False)
    if DECODER == "matching":
        decoder = pymatching.Matching.from_detector_error_model(dem)
    elif DECODER == "bp_osd":
        decoder = BPOSD(model=dem, max_bp_iters=10000, bp_method="min_sum", osd_order=20, osd_method="osd_cs") 
    else: 
        raise Exception("not supported yet")

    predicted = decoder.decode_batch(detectors)
    cnt = 0
    for i in range(len(predicted)):
        logical_errors = predicted[i] ^ observables[i]
        if 1 in logical_errors[:4]:
            cnt += 1

    end_time = time.time()
    with open("memory_ssd.txt", "a") as file:
        file.write(f"({num_rounds}, {end_time - start_time}, {cnt}, {len(predicted)})\n")

if __name__ == "__main__":
    for i in range(13, 26):
        simulate_log_op(i)