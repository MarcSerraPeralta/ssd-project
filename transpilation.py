from qiskit import QuantumCircuit
from qiskit.circuit import Gate

# 1. Define a gate from Set B (The Target Set)
log_cnot = Gate(name='L_CNOT', num_qubits=2, params=[])

# 2. Define a gate from Set A (The Source Set)
log_swap = Gate(name='L_SWAP', num_qubits=2, params=[])

# 3. Create the "Dictionary": Define A in terms of B
# A Swap is 3 CNOTs
swap_definition = QuantumCircuit(2)
swap_definition.append(log_cnot, [0, 1])
swap_definition.append(log_cnot, [1, 0])
swap_definition.append(log_cnot, [0, 1])

log_swap.definition = swap_definition




from qiskit.transpiler import Target, InstructionProperties
from qiskit.circuit.library import UGate, CXGate
from qiskit.circuit import Parameter

gmap = Target()
cnot_props = {
    (0,1): InstructionProperties(duration=5.23e-8, error=0.00038115),
    (1,0): InstructionProperties(duration=4.52e-8, error=0.00032115),
}
gmap.add_instruction(log_cnot, cnot_props)
swap_props = {
    (0,1): InstructionProperties(duration=5.23e-7, error=0.00098115),
    (1,0): InstructionProperties(duration=4.52e-7, error=0.00132115),
}
# gmap.add_instruction(log_swap, swap_props)







from qiskit import transpile

# Create a circuit using gates from Set A
qc = QuantumCircuit(2)
qc.append(log_swap, [0, 1])

# Transpile, forcing the basis to be only gates from Set B
# Qiskit will see 'L_SWAP', realize it's not in the basis, 
# and look at its .definition to find 'L_CNOT'.
decomposed_qc = transpile(qc, optimization_level=3, target=gmap)

decomposed_qc.draw('mpl', filename='my_circuit.png')











# from qiskit import QuantumCircuit, transpile
# from qiskit.transpiler import PassManager
# from qiskit.transpiler.passes import CommutativeCancellation

# def decompose_circuit(qc: QuantumCircuit) -> QuantumCircuit:
#     decomposed_qc = transpile(qc, basis_gates=['s', 'h', 'cx'], optimization_level=3)    
#     pm = PassManager([CommutativeCancellation()])
#     optimized_qc = pm.run(decomposed_qc)
#     return optimized_qc


# qc = QuantumCircuit(3)
# qc.h(0)
# qc.z(1)
# qc.s(2)
# qc.sdg(2)

# optimized_qc = decompose_circuit(qc)
# optimized_qc.draw('mpl', filename='my_circuit.png')