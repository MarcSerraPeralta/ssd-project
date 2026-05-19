import stim
import pymatching
import matplotlib.pyplot as plt
import numpy as np
import argparse
from stimbposd import BPOSD


class SSD:
    coords = stim.Circuit(
    """   
        QUBIT_COORDS(0,-1.5632) 30
        QUBIT_COORDS(1.4864,-0.4832) 31
        QUBIT_COORDS(0.9186,1.2648) 32
        QUBIT_COORDS(-0.9186,1.2648) 33
        QUBIT_COORDS(-1.4864,-0.4832) 34
        QUBIT_COORDS(-0.516,-0.71) 35
        QUBIT_COORDS(0.516,-0.71) 36
        QUBIT_COORDS(0.8346,0.2712) 37
        QUBIT_COORDS(0,0.878) 38
        QUBIT_COORDS(-0.8346,0.2712) 39
        QUBIT_COORDS(0,0) 40
        QUBIT_COORDS(2,-2) 41

        QUBIT_COORDS(2,-2) 53
        QUBIT_COORDS(0,0) 52
        QUBIT_COORDS(-0.8346,0.2712) 51
        QUBIT_COORDS(0,0.878) 50
        QUBIT_COORDS(0.8346,0.2712) 49
        QUBIT_COORDS(0.516,-0.71) 48
        QUBIT_COORDS(-0.516,-0.71) 47
        QUBIT_COORDS(-1.4864,-0.4832) 46
        QUBIT_COORDS(-0.9186,1.2648) 45
        QUBIT_COORDS(0.9186,1.2648) 44
        QUBIT_COORDS(1.4864,-0.4832) 43
        QUBIT_COORDS(0,-1.5632) 42

        QUBIT_COORDS(-0.0005,-1.995) 0
        QUBIT_COORDS(-1.2035,-1.656) 1
        QUBIT_COORDS(-0.4785,-1.2545) 2
        QUBIT_COORDS(0.4785,-1.2545) 3
        QUBIT_COORDS(1.203,-1.656) 4
        QUBIT_COORDS(1.045,-0.843) 5
        QUBIT_COORDS(1.3405,0.067) 6
        QUBIT_COORDS(1.9465,0.6325) 7
        QUBIT_COORDS(1.897,-0.6165) 8
        QUBIT_COORDS(1.124,0.734) 9
        QUBIT_COORDS(0.35,1.2965) 10
        QUBIT_COORDS(0,2.047) 11
        QUBIT_COORDS(1.1725,1.614) 12
        QUBIT_COORDS(-0.35,1.2965) 13
        QUBIT_COORDS(-1.124,0.734) 14
        QUBIT_COORDS(-1.9465,0.6325) 15
        QUBIT_COORDS(-1.1725,1.614) 16
        QUBIT_COORDS(-1.341,0.0675) 17
        QUBIT_COORDS(-1.0455,-0.8425) 18
        QUBIT_COORDS(-1.8975,-0.6165) 19
        QUBIT_COORDS(0,-0.853) 20
        QUBIT_COORDS(0.811,-0.264) 21
        QUBIT_COORDS(0.501,0.6905) 22
        QUBIT_COORDS(-0.501,0.6905) 23
        QUBIT_COORDS(-0.8115,-0.2635) 24
        QUBIT_COORDS(-0.2245,-0.3365) 25
        QUBIT_COORDS(0.2445,-0.3365) 26
        QUBIT_COORDS(0.3955,0.1285) 27
        QUBIT_COORDS(0,0.416) 28
        QUBIT_COORDS(-0.3955,0.1285) 29
    """)

    tau_0 = {
        0: 0,
        1: 14,
        2: 2,
        3: 16,
        4: 24,
        5: 22,
        6: 20,
        7: 23,
        8: 21,
        9: 19,
        10: 10,
        11: 17,
        12: 12,
        13: 26,
        14: 1,
        15: 29,
        16: 3,
        17: 11,
        18: 27,
        19: 9,
        20: 6,
        21: 8,
        22: 5,
        23: 7,
        24: 4,
        25: 25,
        26: 13,
        27: 18,
        28: 28,
        29: 15
    }

    tau_0_pairs = [
        (0, 0),
        (1, 14),
        (2, 2),
        (3, 16),
        (4, 24),
        (5, 22),
        (6, 20),
        (7, 23),
        (8, 21),
        (9, 19),
        (10, 10),
        (11, 17),
        (12, 12),
        (13, 26),
        (15, 29),
        (18, 27),
        (25, 25),
        (28, 28)
    ]

    # commented are the tau_0 invariant qubits with which it overlaps
    # all have 0 pairs (i, tau_0(i))
    x_stab_qubits = [
        [20, 8, 5, 19, 18],  
        [0, 9, 12, 21, 3], # 0, 12 #used to be 6 instead of 3
        [8, 6, 13, 16, 22], 
        [12, 17, 10, 19, 23], # 10, 12
        [2, 0, 14, 24, 16], # 0, 2
        [1, 26, 29, 17, 3], 
        [2, 6, 25, 27, 4], # 2, 25 
        [5, 7, 26, 10, 28], # 10, 28
        [9, 27, 29, 14, 11], 
        [13, 18, 25, 15, 28], # 25, 28
        [23, 24, 20, 21, 22], 
        [1, 7, 11, 15, 4]
    ]

    z_stab_qubits = [
        [0, 1, 2, 3, 4],
        [4, 5, 6, 7, 8],
        [7, 9, 10, 11, 12],
        [11, 13, 14, 15, 16],
        [15, 17, 18, 19, 1],
        [18, 2, 20, 24, 25],
        [20, 3, 5, 21, 26],
        [21, 6, 9, 27, 22],
        [22, 10, 13, 23, 28],
        [23, 14, 29, 17, 24],
        [29, 28, 27, 26, 25],
        [12, 0, 19, 8, 16] #used to be 4 instead of 8
    ]

    logical_x_qubits = [
        [20, 25, 26], # 25
        [21, 27, 26],
        [24, 29, 25], # 25
        [9, 6, 7],
        [18, 1, 2], # 2
        [25, 26, 3, 2], # 2, 25
        [11, 13, 10], # 10
        [20, 24, 29, 11, 26, 7, 8, 16]
    ]

    logical_z_qubits = [
        [20, 22, 8],
        [21, 23, 12],
        [22, 24, 16],
        [9, 14, 0],
        [28, 18, 5],
        [3, 17, 12],
        [5, 10, 19],
        [22, 23, 8, 19]
    ]

    def __init__(self, memory_experiment_type: str, error_p: float):
        self.n_data_qubits = 30
        self.n_x_stabilizers = 12
        self.n_z_stabilizers = 12
        self.distance = 3

        self.H_count = 0
        self.S_count = 0
        self.prev_H_count = 0
        self.prev_S_count = 0

        self.memory_experiment_type = memory_experiment_type
        self.error_p = error_p

        self.circuit = stim.Circuit()
        self._assign_indices_and_coordinates()
        

        
    def _assign_indices_and_coordinates(self):
        self.data_qubits = [i for i in range(self.n_data_qubits)]
        self.x_stabilizers = [i + self.n_data_qubits for i in range(self.n_x_stabilizers)]
        self.z_stabilizers = [i + self.n_data_qubits + self.n_x_stabilizers for i in range(self.n_z_stabilizers)]
        self.qubits = self.data_qubits + self.x_stabilizers + self.z_stabilizers
        self.circuit += self.coords



    def H_gate(self):
        self.H_count = 1 - self.H_count
        if self.S_count and self.H_count:
            raise Exception("NO!!!!!!!!!!!!!! BAD!!!!!!!!!!!!!!")

        self.circuit.append("H", self.data_qubits)
        self.circuit.append("DEPOLARIZE1", self.qubits, self.error_p)
        self.circuit.append("TICK")

        for i in self.data_qubits:
            if i < self.tau_0[i]:
                self.circuit.append("SWAP", [i, self.tau_0[i]])
        self.circuit.append("DEPOLARIZE1", self.qubits, self.error_p)
        self.circuit.append("TICK")


    
    def S_gate(self):
        print("WE DID AN S GATE")
        self.S_count = 1 - self.S_count # assuming S^2 = 1 which is wrong !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        if self.S_count and self.H_count:
            raise Exception("NO!!!!!!!!!!!!!! BAD!!!!!!!!!!!!!!")

        A = [0, 10, 25]
        B = [2, 12, 28]

        for i in self.data_qubits:
            if i < self.tau_0[i]:
                self.circuit.append("CZ", [i, self.tau_0[i]])  
        self.circuit.append("DEPOLARIZE1", self.qubits, self.error_p)
        self.circuit.append("TICK")

        self.circuit.append("S", A)
        self.circuit.append("S_DAG", B)
        self.circuit.append("DEPOLARIZE1", self.qubits, self.error_p)
        self.circuit.append("TICK")



    def find_set_in_list_of_sets(self, to_find: list, to_search_in: list):
        for index, check in enumerate(to_search_in):
            if set(to_find) == set(check):
                return index
        raise Exception("didn't find a nice equivalent of your stabilizer")



    def _init(self):
        self.circuit.append("RX", self.x_stabilizers)
        self.circuit.append("R", self.z_stabilizers)
        if self.memory_experiment_type == "x":
            self.circuit.append("RX", self.data_qubits)
        elif self.memory_experiment_type == "z":
            self.circuit.append("R", self.data_qubits)
        self.circuit.append("DEPOLARIZE1", self.qubits, self.error_p)



    def _cycle(self):
        for x_stab in self.x_stab_qubits:
            self.circuit.append("MPP", [
                element  
                for qubit in x_stab 
                for element in [stim.target_x(qubit), stim.target_combiner()]
            ][:-1], self.error_p)
            self.circuit.append("TICK")

        for z_stab in self.z_stab_qubits:
            self.circuit.append("MPP", [
                element  
                for qubit in z_stab 
                for element in [stim.target_z(qubit), stim.target_combiner()]
            ][:-1], self.error_p)
            self.circuit.append("TICK")

        # self.circuit.append("DEPOLARIZE1", self.qubits, self.error_p)
        # self.circuit.append("TICK")



    def _add_detectors(self, r: int):
        if (self.H_count and self.S_count) or (self.prev_H_count and self.prev_S_count):
            raise Exception("NO!!!!!!!!!!!!!! BAD!!!!!!!!!!!!!!")
    
        # if self.memory_experiment_type == 'x':
        for x_index, x_stab in enumerate(self.x_stab_qubits):
            start_none = [stim.target_rec(-(self.n_z_stabilizers + self.n_x_stabilizers - x_index))]
            start_H = [stim.target_rec(-(self.n_z_stabilizers - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))]
            start_S = [
                stim.target_rec(-(self.n_z_stabilizers + self.n_x_stabilizers - x_index)),
                stim.target_rec(-(self.n_z_stabilizers - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))
            ]

            prev_none = [stim.target_rec(-(self.n_x_stabilizers * 2 + self.n_z_stabilizers * 2 - x_index))]
            prev_H = [stim.target_rec(-(self.n_x_stabilizers + self.n_z_stabilizers * 2 - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))]
            prev_S = [
                stim.target_rec(-(self.n_x_stabilizers * 2 + self.n_z_stabilizers * 2 - x_index)),
                stim.target_rec(-(self.n_x_stabilizers + self.n_z_stabilizers * 2 - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))
            ]

            curr_none = [stim.target_rec(-(self.n_z_stabilizers + self.n_x_stabilizers - x_index))]
            curr_H = [stim.target_rec(-(self.n_z_stabilizers - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))]
            curr_S = [
                stim.target_rec(-(self.n_z_stabilizers + self.n_x_stabilizers - x_index)),
                stim.target_rec(-(self.n_z_stabilizers - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))               
            ]

            if r == 0:
                if self.memory_experiment_type == 'x':
                    self.circuit.append("DETECTOR",
                        start_none if not self.H_count and not self.S_count
                        else start_H if self.H_count and not self.S_count
                        else start_S 
                    )
            else:
                self.circuit.append("DETECTOR",
                    (prev_none if not self.prev_H_count and not self.prev_S_count
                    else prev_H if self.prev_H_count and not self.prev_S_count 
                    else prev_S) 
                    +
                    (curr_none if not self.H_count and not self.S_count
                    else curr_H if self.H_count and not self.S_count
                    else curr_S)
                )

        # elif self.memory_experiment_type == 'z':
        for z_index, z_stab in enumerate(self.z_stab_qubits):
            start_none = [stim.target_rec(-(self.n_z_stabilizers - z_index))]
            start_H = [stim.target_rec(-(self.n_z_stabilizers + self.n_x_stabilizers - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in z_stab], self.x_stab_qubits)))]
            start_S = [stim.target_rec(-(self.n_z_stabilizers - z_index))]

            prev_none = [stim.target_rec(-(self.n_z_stabilizers * 2 + self.n_x_stabilizers - z_index))]
            prev_H = [stim.target_rec(-(self.n_z_stabilizers * 2 + self.n_x_stabilizers * 2 - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in z_stab], self.x_stab_qubits)))]
            prev_S = [stim.target_rec(-(self.n_z_stabilizers * 2 + self.n_x_stabilizers - z_index))]

            curr_none = [stim.target_rec(-(self.n_z_stabilizers - z_index))]
            curr_H = [stim.target_rec(-(self.n_z_stabilizers + self.n_x_stabilizers - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in z_stab], self.x_stab_qubits)))]
            curr_S = [stim.target_rec(-(self.n_z_stabilizers - z_index))]

            if r == 0:
                if self.memory_experiment_type == 'z':
                    self.circuit.append("DETECTOR",
                        start_none if not self.H_count and not self.S_count
                        else start_H if self.H_count and not self.S_count
                        else start_S 
                    )
            else:
                self.circuit.append("DETECTOR",
                    (prev_none if not self.prev_H_count and not self.prev_S_count
                    else prev_H if self.prev_H_count and not self.prev_S_count
                    else prev_S) 
                    +
                    (curr_none if not self.H_count and not self.S_count
                    else curr_H if self.H_count and not self.S_count
                    else curr_S)
                )

            


    def _final_measurement(self):
        if self.S_count:
            raise Exception("you did the S-gate an odd number of times. we don't want that")
        
        if self.memory_experiment_type == 'x':
            self.circuit.append("MX" if not self.H_count else "MZ", list(reversed(self.data_qubits)), self.error_p)
            for x_index, x_stab in enumerate(self.x_stab_qubits):
                prev_none = [stim.target_rec(-(self.n_x_stabilizers + self.n_z_stabilizers + self.n_data_qubits - x_index))]
                prev_H = [stim.target_rec(-(self.n_z_stabilizers + self.n_data_qubits - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))]
                prev_S = [
                    stim.target_rec(-(self.n_x_stabilizers + self.n_z_stabilizers + self.n_data_qubits - x_index)),
                    stim.target_rec(-(self.n_z_stabilizers + self.n_data_qubits - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in x_stab], self.z_stab_qubits)))
                ]
                self.circuit.append(
                    "DETECTOR",
                        (prev_none if not self.prev_H_count and not self.prev_S_count
                        else prev_H if self.prev_H_count and not self.prev_S_count
                        else prev_S)
                    + [
                        stim.target_rec(-((qubit if not self.H_count else self.tau_0[qubit]) + 1)) for qubit in x_stab
                    ]
                ) 
            for index, logical_x in enumerate(self.logical_x_qubits):
                    self.circuit.append("OBSERVABLE_INCLUDE", [stim.target_rec(-((qubit if not self.H_count else self.tau_0[qubit]) + 1)) for qubit in logical_x], index)

        elif self.memory_experiment_type == 'z':
            self.circuit.append("MZ" if not self.H_count else "MX", list(reversed(self.data_qubits)), self.error_p)
            for z_index, z_stab in enumerate(self.z_stab_qubits):
                prev_none = [stim.target_rec(-(self.n_z_stabilizers + self.n_data_qubits - z_index))]
                prev_H = [stim.target_rec(-(self.n_z_stabilizers + self.n_x_stabilizers + self.n_data_qubits - self.find_set_in_list_of_sets([self.tau_0[qubit] for qubit in z_stab], self.x_stab_qubits)))]
                prev_S = [stim.target_rec(-(self.n_z_stabilizers + self.n_data_qubits - z_index))]
                self.circuit.append(
                    "DETECTOR",
                        (prev_none if not self.prev_H_count and not self.prev_S_count
                        else prev_H if self.prev_H_count and not self.prev_S_count
                        else prev_S)
                    + [
                        stim.target_rec(-((qubit if not self.H_count else self.tau_0[qubit]) + 1)) for qubit in z_stab
                    ]
                ) 
            for index, logical_z in enumerate(self.logical_z_qubits):
                self.circuit.append("OBSERVABLE_INCLUDE", [stim.target_rec(-((qubit if not self.H_count else self.tau_0[qubit]) + 1)) for qubit in logical_z], index)        
        self.circuit.append("TICK")

        

    def qec(self, rounds: int, experiment: str):
        self._init()

        for r in range(rounds):
            if experiment == "H":
                self.H_gate()
            elif experiment == "S":
                self.S_gate()
            self._cycle()
            self._add_detectors(r)
            self.prev_S_count = self.S_count
            self.prev_H_count = self.H_count
            
        self._final_measurement()
            



if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--memory_type", type=str, default='z')
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--decoder", type=str, default="matching")
    parser.add_argument("--experiment", type=str, default="no")
   
    args = parser.parse_args()

    memory_type = args.memory_type
    rounds = args.rounds
    decoder_type = args.decoder
    experiment = args.experiment

    P = [0.1, 0.05, 0.01, 0.005, 0.001]
    P_l = []
    P_l_err = []
    for p in P:
        ssd = SSD(memory_type, p)
        ssd.qec(rounds, experiment)
        # print(ssd.circuit)

        # svg = ssd.circuit.diagram(type="timeslice-svg")
        # with open(f"circuit_{memory_type}_memory_p={p}.svg", "w") as f:
        #     f.write(str(svg))

        sampler = ssd.circuit.compile_detector_sampler()
        detectors, observables = sampler.sample(
            shots=100000,
            separate_observables=True
        )

        dem = ssd.circuit.detector_error_model(decompose_errors=False)
        # print(dem)
        # for error in dem:
        #     edge_weight = len([blah for blah in error.targets_copy() if blah.is_relative_detector_id()])
        #     if edge_weight >= 3:
        #         print(error)
        ssd.circuit.explain_detector_error_model_errors()
        if decoder_type == "matching":
            decoder = pymatching.Matching.from_detector_error_model(dem)
        elif decoder_type == "bp_osd":
            decoder = BPOSD(dem, max_bp_iters=5) #default = 20
        else: 
            raise Exception("not supported yet")

        predicted = decoder.decode_batch(detectors)
        cnt = 0
        for i in range(len(predicted)):
            logical_errors = predicted[i] ^ observables[i]
            if 1 in logical_errors:
                cnt += 1
        p_l = cnt / len(predicted)
        p_l_err = np.sqrt(p_l * (1 - p_l) / len(predicted))
        print(f"this is p = {p} and p_l = {p_l}")
        P_l.append(p_l)
        P_l_err.append(p_l_err)    
    
    plt.figure()
    plt.errorbar(
        P,
        P_l,
        yerr=P_l_err,
        fmt='o',
        capsize=3,
        markersize=5,
        linestyle='-'
    )
    # plt.plot(P, P_l, marker='o')
    plt.title(f"P vs P_l {rounds} rounds {memory_type} memory + {experiment} gates")
    plt.xlabel("Physical error rate p")
    plt.ylabel("Logical error rate p_L")
    plt.xscale("log")
    plt.yscale("log")
    plt.grid(True)
    plt.savefig(f"new_mpp_both_stabs/P_vs_PL_{rounds}_rounds_{memory_type}_memory_{experiment}_gates.png", dpi=300, bbox_inches="tight")
    plt.close()

    