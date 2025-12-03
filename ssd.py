import stim

x_stab_qubits = [
    [20, 8, 5, 19, 18],
    [0, 9, 12, 21, 6],
    [8, 6, 13, 16, 22],
    [12, 17, 10, 19, 23],
    [2, 0, 14, 24, 16],
    [1, 26, 29, 17, 3],
    [2, 6, 25, 27, 4],
    [5, 7, 26, 10, 28],
    [9, 27, 29, 14, 11],
    [13, 18, 25, 15, 28],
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
    [12, 0, 19, 4, 16]
]


class SSD:

    def __init__(self):
        self.n_data_qubits = 30
        self.n_x_stabilizers = 12
        self.n_z_stabilizers = 12
        self.distance = 3

        self.x_stab_qubits = x_stab_qubits
        self.z_stab_qubits = z_stab_qubits

        self.circuit = stim.Circuit()
        self._assign_indices_and_coordinates()
        
        
    def _assign_indices_and_coordinates(self):
        self.x_stabilizers = [i for i in range(self.n_x_stabilizers)]
        self.data_qubits = [i + self.n_x_stabilizers for i in range(self.n_data_qubits)]
        self.z_stabilizers = [i + self.n_data_qubits + self.n_x_stabilizers for i in range(self.n_z_stabilizers)]
        self.qubits = self.x_stabilizers + self.data_qubits + self.z_stabilizers
        #coordinates!!!

        
    def _qec_cycle(self):
        list_x = []
        for qubits in self.x_stab_qubits:
            list_x.append([stim.target_x(qubit) for qubit in qubits])
        self.circuit.append("MPP", list_x)

        list_z = []
        for qubits in self.z_stab_qubits:
            list_z.append([stim.target_z(qubit) for qubit in qubits])
        self.circuit.append("MPP", list_z)

        self.circuit.append("TICK")

    def qec(self, rounds: int):
        #reset + depol

        for r in range(rounds):
            self._qec_cycle()
            self.circuit.append("DEPOLARIZE", self.qubits, 0.01)

            for z_index in range(self.n_z_stabilizers):
                if r == 0:
                    self.circuit.append("DETECTOR", rec[-(self.n_z_stabilizers - z_index)])
                else:
                    self.circuit.append(
                        "DETECTOR",
                        [
                            rec[-(self.n_z_stabilizers - z_index + self.n_x_stabilizers + self.n_z_stabilizers)],
                            rec[-(self.n_z_stabilizers - z_index)]
                        ]
                    )

        # final measurement





if __name__ == "__main__":
    circuit = stim.Circuit("MPP X1*Y2*Z3")
    for instruction in circuit:
        print(instruction.targets_copy())
    
    # ssd = SSD()
    # ssd.qec(2)
    # sampler = circuit.compile_detector_sampler()
    # stats = sampler.sample(shots=100)
    # print(stats)