from qiskit import QuantumCircuit
from qiskit.circuit import Gate
from qiskit.transpiler import Target, InstructionProperties

from permutations import tau_0, r as sigma_r, s as sigma_s

# cica symplectic basis gasita de mn
# logical_x_qubits = [
#     [1, 2, 18],
#     [6, 7, 9],
#     [11, 12, 16],
#     [3, 4, 5]
# ]

# logical_z_qubits = [
#     [1, 7, 26, 0, 14, 9],
#     [0, 14, 9],
#     [1, 7, 26, 6, 2, 16],
#     [15, 4, 25]
# ]


logical_x_qubits = [
    [20, 25, 26], 
    [21, 27, 26],
    [24, 29, 25], 
    [9, 6, 7],
]

logical_z_qubits = [
    [20, 22, 8],
    [21, 23, 12],
    [22, 24, 16],
    [9, 14, 0],
]

log_h_like = Gate(name='L_H_LIKE', num_qubits=30, params=[])
log_s_like = Gate(name='L_S_LIKE', num_qubits=30, params=[])
log_sigma_r = Gate(name='L_SIGMA_R', num_qubits=30, params=[])
log_sigma_s = Gate(name='L_SIGMA_S', num_qubits=30, params=[])

log_h_like_properties = {
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29): 
        InstructionProperties(error=0)
}
log_s_like_properties = {
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29): 
        InstructionProperties(error=0.1)
}
log_sigma_r_properties = {
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29): 
        InstructionProperties(error=0)
}
log_sigma_s_properties = {
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29): 
        InstructionProperties(error=0)
}

target = Target()
target.add_instruction(log_h_like, log_h_like_properties)
target.add_instruction(log_s_like, log_s_like_properties)
target.add_instruction(log_sigma_r, log_sigma_r_properties)
target.add_instruction(log_sigma_s, log_sigma_s_properties)

log_h = [Gate(name=f"H{i}", num_qubits=30, params=[]) for i in range(4)]
log_s = [Gate(name=f"S{i}", num_qubits=30, params=[]) for i in range(4)]
log_cnot = [[Gate(name=f"CNOT{i}{j}", num_qubits=30, params=[]) for j in range(4)] for i in range(4)]



class GateSequence:
    log_x_init = [[logical_x_qubits[i], []] for i in range(4)]
    log_z_init = [[[], logical_z_qubits[i]] for i in range(4)]

    def __init__(self, sequence, log_x, log_z):
        self.sequence = sequence
        self.log_x = log_x
        self.log_z = log_z

    def __str__(self):
        return (
            f"---------------------------"
            f"Gate Sequence: {str(self.sequence)}\n"
            f"Log X Init:    {self.log_x}\n"
            f"Log Z Init:    {self.log_z}\n"
            f"---------------------------"
        )

    def initialize():
        sequence = []
        log_x = GateSequence.log_x_init
        log_z = GateSequence.log_z_init
        return GateSequence(sequence, log_x, log_z)


    def new_log_op_h_like(self, log_op: list) -> list:
        return [[
                [tau_0[qubit] for qubit in log_op[i][1]],
                [tau_0[qubit] for qubit in log_op[i][0]], 
            ] for i in range(4)
        ]
    
    def apply_h_like(self):
        new_sequence = self.sequence + ["H_LIKE"]
        new_log_x = self.new_log_op_h_like(self.log_x)
        new_log_z = self.new_log_op_h_like(self.log_z)
        return GateSequence(new_sequence, new_log_x, new_log_z)
    
    def new_log_op_s_like(self, log_op: list) -> list:
        return [[
                log_op[i][0], 
                list(
                    set(log_op[i][1]) | set([tau_0[qubit] for qubit in log_op[i][0]])
                ) 
            ] for i in range(4)
        ]

    def apply_s_like(self):
        new_sequence = self.sequence + ["S_LIKE"]
        new_log_x = self.new_log_op_s_like(self.log_x)
        new_log_z = self.new_log_op_s_like(self.log_z)
        return GateSequence(new_sequence, new_log_x, new_log_z)

    def new_log_op_sigma(self, log_op: list, sigma: tuple) -> list:
        return [[
                [sigma[qubit] for qubit in log_op[i][0]],
                [sigma[qubit] for qubit in log_op[i][1]]
            ] for i in range(4)
        ]

    def apply_sigma_r(self):
        new_sequence = self.sequence + ["SIGMA_R"]
        new_log_x = self.new_log_op_sigma(self.log_x, sigma_r)
        new_log_z = self.new_log_op_sigma(self.log_z, sigma_r)
        return GateSequence(new_sequence, new_log_x, new_log_z)

    def apply_sigma_s(self):
        new_sequence = self.sequence + ["SIGMA_S"]
        new_log_x = self.new_log_op_sigma(self.log_x, sigma_s)
        new_log_z = self.new_log_op_sigma(self.log_z, sigma_s)
        return GateSequence(new_sequence, new_log_x, new_log_z)
    


    def are_other_log_ops_invariant(self, invariant_x: list, invariant_z: list, index1: int, index2: int) -> bool:
        for i in range(4):
            if i == index1 or i == index2: 
                continue
            if not invariant_x[i] or not invariant_z[i]:
                return False
        return True

    def is_logical_gate(self) -> tuple | bool:
        invariant_x = [self.log_x[i] == GateSequence.log_x_init[i] for i in range(4)]
        invariant_z = [self.log_z[i] == GateSequence.log_z_init[i] for i in range(4)]
        for i in range(4):
            if not self.are_other_log_ops_invariant(invariant_x, invariant_z, i, -1):
                continue
            if self.log_x[i] == GateSequence.log_z_init[i] and self.log_z[i] == GateSequence.log_x_init[i]:
                return ("H", i)
            if self.log_x[i] == [GateSequence.log_x_init[i][0], GateSequence.log_z_init[i][1]] and self.log_z[i] == GateSequence.log_z_init[i]:
                return ("S", i)
        for i in range(4):
            for j in range(4):
                if i == j:
                    continue
                if not self.are_other_log_ops_invariant(invariant_x, invariant_z, i, j):
                    continue
                if (
                    self.log_x[i] == GateSequence.log_x_init[i] 
                    and self.log_x[j] == [list(set(GateSequence.log_x_init[i][0]) | set(GateSequence.log_x_init[j][0])), []] 
                    and self.log_z[i] == [[], list(set(GateSequence.log_z_init[i][1]) | set(GateSequence.log_z_init[j][1]))]
                    and self.log_z[j] == GateSequence.log_z_init[j]
                ):
                    return ("CNOT", (i, j))
        return False
    

if __name__ == "__main__":
    isH = [0 for _ in range(4)]
    isS = [0 for _ in range(4)]
    isCNOT = [[0 for _ in range(4)] for _ in range(4)]
    queue = [GateSequence.initialize()]
    checked = set()
    while 0 in isH or 0 in isS or any(0 in sublist for sublist in isCNOT):
        gs = queue.pop(0)
        hashable_log_x = ((tuple(gs.log_x[i][0]), tuple(gs.log_x[i][1])) for i in range(4))
        hashable_log_z = ((tuple(gs.log_z[i][0]), tuple(gs.log_z[i][1])) for i in range(4))
        if (hashable_log_x, hashable_log_z) in checked:
            continue
        checked.add((hashable_log_x, hashable_log_z))

        with_h_like = gs.apply_h_like()
        with_s_like = gs.apply_s_like()
        with_sigma_r = gs.apply_sigma_r()
        with_sigma_s = gs.apply_sigma_s()
        queue.append(with_h_like)
        queue.append(with_s_like)
        queue.append(with_sigma_r)
        queue.append(with_sigma_s)

        is_logical_gate = gs.is_logical_gate()
        # print(f"gs = {gs}")
        # print(is_logical_gate)
        if is_logical_gate == False:
            continue
        gate, index = is_logical_gate
        if gate == "H":
            isH[index] = gs
        if gate == "S":
            isS[index] = gs
        if gate == "CNOT":
            isCNOT[index[0]][index[1]] = gs
        print(f"{gate} GATE ON INDEX {index}")
        print(gs)
    
    # print(isH)


    






