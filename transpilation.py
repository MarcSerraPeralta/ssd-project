import numpy as np
from qiskit.quantum_info import Clifford
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import Target, InstructionProperties
from logical_gates_def_old import h_like

    # ([row[i] for i in range(len(row))] + [0])
    # for row in h_like

h_squared = ((1, 0, 0, 0, 0, 0, 0, 0), (0, 1, 0, 0, 0, 0, 0, 0), (0, 0, 1, 0, 0, 0, 0, 0), (0, 0, 0, 1, 0, 0, 0, 0), (0, 0, 0, 0, 1, 0, 0, 0), (0, 0, 0, 0, 0, 1, 0, 0), (0, 0, 0, 0, 0, 0, 1, 0), (0, 0, 0, 0, 0, 0, 0, 1))

symp_mat = np.array([
    [row[i] for i in range(len(row))]
    for row in h_like
], dtype=bool)
cliff = Clifford(symp_mat)
custom_h = cliff.to_instruction()
custom_h.name = "my_symp_gate"

print(f"this is the symplectic matrix: {cliff.symplectic_matrix}")

target = Target(num_qubits=4)
props = {
    (0, 1, 2, 3): InstructionProperties(duration=5e-8, error=0)
}
target.add_instruction(custom_h, props)

symp_mat_squared = np.array([
    [row[i] for i in range(len(row))]
    for row in h_squared
], dtype=bool)
cliff_squared = Clifford(symp_mat_squared)
custom_h_squared = cliff_squared.to_instruction()
custom_h_squared.name = "my_symp_gate_squared"



qc = QuantumCircuit(4)
qc.append(custom_h_squared, [0, 1, 2, 3])
print(qc)
print(qc.decompose())

transpiled_qc = transpile(qc, target=target, optimization_level=0)
print("the transpiled qc:")
print(transpiled_qc)


# from qiskit import QuantumCircuit
# from qiskit.circuit import Gate

# # 1. Define a gate from Set B (The Target Set)
# log_cnot = Gate(name='L_CNOT', num_qubits=2, params=[])

# # 2. Define a gate from Set A (The Source Set)
# log_swap = Gate(name='L_SWAP', num_qubits=2, params=[])

# # 3. Create the "Dictionary": Define A in terms of B
# # A Swap is 3 CNOTs
# swap_definition = QuantumCircuit(2)
# swap_definition.append(log_cnot, [0, 1])
# swap_definition.append(log_cnot, [1, 0])
# swap_definition.append(log_cnot, [0, 1])

# log_swap.definition = swap_definition




# from qiskit.transpiler import Target, InstructionProperties
# from qiskit.circuit.library import UGate, CXGate
# from qiskit.circuit import Parameter

# gmap = Target()
# cnot_props = {
#     (0,1): InstructionProperties(duration=5.23e-8, error=0.00038115),
#     (1,0): InstructionProperties(duration=4.52e-8, error=0.00032115),
# }
# gmap.add_instruction(log_cnot, cnot_props)
# swap_props = {
#     (0,1): InstructionProperties(duration=5.23e-7, error=0.00098115),
#     (1,0): InstructionProperties(duration=4.52e-7, error=0.00132115),
# }
# # gmap.add_instruction(log_swap, swap_props)







# from qiskit import transpile

# # Create a circuit using gates from Set A
# qc = QuantumCircuit(2)
# qc.append(log_swap, [0, 1])

# # Transpile, forcing the basis to be only gates from Set B
# # Qiskit will see 'L_SWAP', realize it's not in the basis, 
# # and look at its .definition to find 'L_CNOT'.
# decomposed_qc = transpile(qc, optimization_level=3, target=gmap)

# decomposed_qc.draw('mpl', filename='my_circuit.png')











# # from qiskit import QuantumCircuit, transpile
# # from qiskit.transpiler import PassManager
# # from qiskit.transpiler.passes import CommutativeCancellation

# # def decompose_circuit(qc: QuantumCircuit) -> QuantumCircuit:
# #     decomposed_qc = transpile(qc, basis_gates=['s', 'h', 'cx'], optimization_level=3)    
# #     pm = PassManager([CommutativeCancellation()])
# #     optimized_qc = pm.run(decomposed_qc)
# #     return optimized_qc


# # qc = QuantumCircuit(3)
# # qc.h(0)
# # qc.z(1)
# # qc.s(2)
# # qc.sdg(2)

# # optimized_qc = decompose_circuit(qc)
# # optimized_qc.draw('mpl', filename='my_circuit.png')