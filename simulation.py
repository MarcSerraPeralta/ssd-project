import stim
import pymatching
import matplotlib.pyplot as plt
import numpy as np
import argparse
from stimbposd import BPOSD


from qec_util.distance import get_circuit_distance

from surface_sim.layouts import ssd_code
from surface_sim.models import CircuitNoiseModel
from surface_sim import Detectors
from surface_sim.experiments.small_stellated_dodecahedron_code import memory_experiment, repeated_h_like_experiment, repeated_s_like_experiment

parser = argparse.ArgumentParser()

parser.add_argument("--memory_type", type=str, default='z')
parser.add_argument("--rounds", type=int, default=2)
parser.add_argument("--decoder", type=str, default="matching")
parser.add_argument("--experiment", type=str, default="no")

args = parser.parse_args()

layout = ssd_code()
model = CircuitNoiseModel(layout.qubit_inds)

NUM_ROUNDS = args.rounds
DATA_INIT = {q: 0 for q in layout.data_qubits}
ROT_BASIS = True if args.memory_type == 'x' else False 
MEAS_RESET = True
DECODER = args.decoder

P = [0.1]#, 0.05, 0.01, 0.005, 0.001]
P_l = []
P_l_err = []
for p in P:
    detectors = Detectors.from_layouts(layout)
    model.setup.set_var_param("prob", p)
    if args.experiment == "no":
        ssd_circuit = memory_experiment(
            model,
            layout,
            detectors,
            num_rounds=NUM_ROUNDS,
            data_init=DATA_INIT,
            rot_basis=ROT_BASIS,
            anc_reset=MEAS_RESET,
        )
    elif args.experiment == "H":
        ssd_circuit = repeated_h_like_experiment(
            model,
            layout,
            detectors,
            NUM_ROUNDS,
            1,
            data_init=DATA_INIT,
            rot_basis=ROT_BASIS,
            anc_reset=MEAS_RESET,
        )
    elif args.experiment == "S":
        ssd_circuit = repeated_s_like_experiment(
            model,
            layout,
            detectors,
            NUM_ROUNDS,
            1,
            data_init=DATA_INIT,
            rot_basis=ROT_BASIS,
            anc_reset=MEAS_RESET,
        )
    else:
        raise Exception("experiment type not supported yet")

    # svg = ssd_circuit.diagram(type="timeslice-svg")
    # with open(f"circuit_{args.memory_type}_memory_p={p}.svg", "w") as f:
    #     f.write(str(svg))

    # sampler = ssd_circuit.compile_detector_sampler()
    # detectors, observables = sampler.sample(
    #     shots=100000,
    #     separate_observables=True
    # )

    dem = ssd_circuit.detector_error_model(decompose_errors=False)
    print(get_circuit_distance(dem))
#     if DECODER == "matching":
#         decoder = pymatching.Matching.from_detector_error_model(dem)
#     elif DECODER == "bp_osd":
#         decoder = BPOSD(dem, max_bp_iters=1) #default = 20
#     else: 
#         raise Exception("not supported yet")

#     predicted = decoder.decode_batch(detectors)
#     cnt = 0
#     for i in range(len(predicted)):
#         logical_errors = predicted[i] ^ observables[i]
#         if 1 in logical_errors:
#             cnt += 1
#     p_l = cnt / len(predicted)
#     p_l_err = np.sqrt(p_l * (1 - p_l) / len(predicted))
#     print(f"this is p = {p} and p_l = {p_l}")
#     P_l.append(p_l)
#     P_l_err.append(p_l_err)    

# plt.figure()
# plt.errorbar(
#     P,
#     P_l,
#     yerr=P_l_err,
#     fmt='o',
#     capsize=3,
#     markersize=5,
#     linestyle='-'
# )
# plt.title(f"P vs P_l {args.memory_type} memory + {args.experiment} gates")
# plt.xlabel("Physical error rate p")
# plt.ylabel("Logical error rate p_L")
# plt.xscale("log")
# plt.yscale("log")
# plt.grid(True)
# plt.savefig(f"marc_simulation/P_vs_PL_{args.memory_type}_memory_{args.experiment}_gates.png", dpi=300, bbox_inches="tight")
# plt.close()