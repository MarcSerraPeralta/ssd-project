from surface_sim.layouts import ssd_code
from surface_sim.models import CircuitNoiseModel
from surface_sim import Detectors
from surface_sim.experiments.small_stellated_dodecahedron_code import memory_experiment

layout = ssd_code()
model = CircuitNoiseModel(layout.qubit_inds)
detectors = Detectors.from_layouts(layout)

NUM_ROUNDS = 3
DATA_INIT = {q: 0 for q in layout.data_qubits}
ROT_BASIS = True
MEAS_RESET = True
PROB = 1e-5

model.setup.set_var_param("prob", PROB)
stim_circuit = memory_experiment(
    model,
    layout,
    detectors,
    num_rounds=NUM_ROUNDS,
    data_init=DATA_INIT,
    rot_basis=ROT_BASIS,
    anc_reset=MEAS_RESET,
)

print(stim_circuit)






# import surface_sim
# from surface_sim.layouts import rot_surface_code
# from surface_sim.models import CircuitNoiseModel
# from surface_sim import Detectors
# from surface_sim.experiments.rot_surface_code_css import memory_experiment

# # prepare the layout, model, and detectors objects
# layout = rot_surface_code(distance=3)
# model = CircuitNoiseModel(layout.qubit_inds)
# detectors = Detectors.from_layouts(layout)

# # create a memory experiment
# NUM_ROUNDS = 3
# DATA_INIT = {q: 0 for q in layout.data_qubits}
# ROT_BASIS = True  # X basis
# MEAS_RESET = True  # reset after ancilla measurements
# PROB = 1e-5

# model.setup.set_var_param("prob", PROB)
# stim_circuit = memory_experiment(
#     model,
#     layout,
#     detectors,
#     num_rounds=NUM_ROUNDS,
#     data_init=DATA_INIT,
#     rot_basis=ROT_BASIS,
#     anc_reset=MEAS_RESET,
# )
# print(dir(surface_sim.layouts))