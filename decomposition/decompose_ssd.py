# from sage.all import matrix as sage_matrix
# from sage.all import GF as sage_gf
import numpy as np

import math

import sympy as sp
from sympy import Matrix, Symbol, GF
from sympy.polys.matrices.domainmatrix import DM

from auxiliary_files.random_matrices import matrices
from auxiliary_files.inv_symm_matrices import matrices as invertible_symmetric_matrices
from auxiliary_files.logical_symplectic_gates import h_like, s_like, sigma_r, sigma_s
from auxiliary_files.sigma import solve_bit_string_addition

MATRIX_SIZE = 8
d = MATRIX_SIZE // 2

h1 = np.array([ [0,0,0,0,1,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [1,0,0,0,0,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ])



def create_omega(d: int) -> np.array:
    """
    Creates the omega matrix (from the symplectic matrix definition) of size 2d.
    """
    omega = []
    for i in range(d):
        row = np.zeros(2 * d)
        row[d + i] = 1
        omega.append(row)
    for i in range(d):
        row = np.zeros(2 * d)
        row[i] = 1
        omega.append(row)
    return np.array(omega)
omega = create_omega(MATRIX_SIZE // 2)



def is_symplectic(matrix: np.array) -> bool:
    """
    Checks if a matrix is symplectic.
    """
    return np.array_equal((matrix.T @ omega @ matrix) % 2, omega)



def get_upper_left_block(matrix: np.array) -> np.array:
    return matrix[:d, :d]

def get_upper_right_block(matrix: np.array) -> np.array:
    return matrix[:d, d:]

def get_lower_left_block(matrix: np.array) -> np.array:
    return matrix[d:, :d]



def get_diagonal_matrix(gamma: tuple, d: int = d) -> np.array:
    """
    Computes a diagonal matrix where a cell (i, i) is 0 if i is in the set gamma.
    """
    D = np.zeros((d, d), dtype=int)
    for i in range(d):
        if i not in gamma:
            D[i][i] = 1
    return D


def factorize(matrix: np.array) -> tuple:
    """
    Writes the given matrix as a product of 2 invertible symmetric matrices.
    """
    transpose = DM(matrix.T, GF(2))
    matrix = DM(matrix, GF(2))
    for X in invertible_symmetric_matrices:
        X = DM(X, GF(2))
        if X.matmul(transpose).matmul(X.inv()) == matrix:
            return X, transpose.matmul(X.inv())
    raise Exception("Can't factorize A1! There is no symmetric invertible X!")



def decompose5(matrix: np.array) -> tuple:
    """
    Decomposes the matrix using Algorithm 1 from Jin, Lin & Xiao (2022).
    """
    if not is_symplectic(matrix):
        raise Exception(f"The matrix {matrix} is not symplectic.")

    # step 1
    A = get_upper_left_block(matrix)

    # step 2
    _, gamma = DM(A.T, GF(2)).rref() 

    # step 3
    D = get_diagonal_matrix(gamma)

    # step 4
    D_block = np.block([[np.eye(d), D], [np.zeros((d, d)), np.eye(d)]])
    AB = (D_block @ matrix) % 2
    A1 = get_upper_left_block(AB)
    B1 = get_upper_right_block(AB)
    A2 = get_lower_left_block(AB)

    # step 5
    P1, P2 = factorize(A1)

    # steps 6-9
    A1 = DM(A1, GF(2))
    B1 = DM(B1, GF(2))
    A2 = DM(A2, GF(2))

    S = A2.matmul(A1.inv()) + P1.inv().matmul(A1.inv()) - P1.inv()
    T = P1
    U = P2 - P1.inv() 
    V = A1.inv().matmul(B1) - P2.inv()

    S = np.array(S.to_Matrix().tolist(), dtype=np.uint8)
    T = np.array(T.to_Matrix().tolist(), dtype=np.uint8)
    U = np.array(U.to_Matrix().tolist(), dtype=np.uint8)
    V = np.array(V.to_Matrix().tolist(), dtype=np.uint8)

    # Verification
    S_block = np.block([[np.eye(d), np.zeros((d, d))], [S, np.eye(d)]])
    T_block = np.block([[np.eye(d), T], [np.zeros((d, d)), np.eye(d)]])
    U_block = np.block([[np.eye(d), np.zeros((d, d))], [U, np.eye(d)]])
    V_block = np.block([[np.eye(d), V], [np.zeros((d, d)), np.eye(d)]])

    if not np.array_equal((D_block @ S_block @ T_block @ U_block @ V_block) % 2, matrix):
        raise Exception("Verification failed.")
    
    return D, S, T, U, V

    



def generate_permutation_matrices(generators: list, start_matrix: np.array = np.eye(MATRIX_SIZE, dtype=int)) -> list:
    """
    Generates the group of permutation matrices based on the generators.
    """
    group = [start_matrix]
    queue = [start_matrix]
    while queue:
        current = queue.pop(0)
        for generator in generators:
            new_permutation = (generator @ current) % 2
            if not any(np.array_equal(new_permutation, x) for x in group):
                group.append(new_permutation)
                queue.append(new_permutation)
    return group



def generate_gates(permutations: list, start_gate: np.array) -> list:
    """
    Generates all gates related to the start_matrix through a permutation.
    """
    gates = list()
    for permutation in permutations:
        inverse = np.array(DM(permutation, GF(2)).inv().to_list(), dtype=int)
        gate = (permutation @ start_gate @ inverse) % 2
        if not any(np.array_equal(gate, x) for x in gates):
            gates.append(gate)
    return gates



def generate_hsh_gates(h_gates: list, s_gates: list) -> list:
    """
    Generates all HSH gates from the given lists of H gates and S gates.
    """
    gates = list()
    for h_gate in h_gates:
        inverse = np.array(DM(h_gate, GF(2)).inv().to_list(), dtype=int)
        for s_gate in s_gates:
            gate = (h_gate @ s_gate @ inverse) % 2
            if not any(np.array_equal(gate, x) for x in gates):
                gates.append(gate)
    return gates



def matrix_to_bitstring(matrix: np.array) -> str:
    """
    Writes a symmetric matrix as a bitstring using only its upper triangle values.
    """
    str = ""
    for i in range(d):
        for j in range(d):
            if matrix[i][j] == 0:
                str += "0"
            elif matrix[i][j] == 1:
                str += "1"
    return str



def decompose_symmetric_matrix(matrix: np.array, gates_as_bitstrings: list) -> list:
    """
    Writes a matrix with a symmetric upper right or lower left corner as a product of S and HSH gates.
    """
    matrix_as_bitstring = matrix_to_bitstring(matrix)
    zero_bitstring = matrix_to_bitstring(np.zeros((d, d)))
    return solve_bit_string_addition(matrix_as_bitstring, zero_bitstring, gates_as_bitstrings)



def decompose_symplectic_matrix(matrix: np.array, s_gates: list, hsh_gates: list) -> tuple:
    """
    Decomposes a symplectic matrix into at most 50 S and HSH gates.
    """
    s_gates_as_bitstrings = [matrix_to_bitstring(get_lower_left_block(gate)) for gate in s_gates]
    hsh_gates_as_bitstrings = [matrix_to_bitstring(get_upper_right_block(gate)) for gate in hsh_gates]

    D, S, T, U, V = decompose5(matrix)
    decomposed_D = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(D, hsh_gates_as_bitstrings)]
    decomposed_S = [s_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(S, s_gates_as_bitstrings)]
    decomposed_T = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(T, hsh_gates_as_bitstrings)]
    decomposed_U = [s_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(U, s_gates_as_bitstrings)]
    decomposed_V = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(V, hsh_gates_as_bitstrings)]

    product = np.eye(MATRIX_SIZE, dtype=int)
    decomposition_indices = list()
    for i in decomposed_D:
        product = product @ hsh_gates[i] % 2
        decomposition_indices.append(i + len(s_gates))
    for i in decomposed_S:
        product = product @ s_gates[i] % 2
        decomposition_indices.append(i)
    for i in decomposed_T:
        product = product @ hsh_gates[i] % 2
        decomposition_indices.append(i + len(s_gates))
    for i in decomposed_U:
        product = product @ s_gates[i] % 2
        decomposition_indices.append(i)
    for i in decomposed_V:
        product = product @ hsh_gates[i] % 2
        decomposition_indices.append(i + len(s_gates))

    if not np.array_equal(matrix, product):
        raise Exception("Wrong final decomposition for the matrix!")

    return decomposition_indices, len(decomposed_D) + len(decomposed_S) + len(decomposed_T) + len(decomposed_U) + len(decomposed_V)



def decompose_transposed_symplectic_matrix(transposed_matrix: np.array, s_gates: list, hsh_gates: list) -> tuple:
    """
    Decomposes the transpose of a symplectic matrix into at most 50 S and HSH gates.
    """
    s_gates_as_bitstrings = [matrix_to_bitstring(get_lower_left_block(gate)) for gate in s_gates]
    hsh_gates_as_bitstrings = [matrix_to_bitstring(get_upper_right_block(gate)) for gate in hsh_gates]

    D, S, T, U, V = decompose5(transposed_matrix) 
    # from here, we return to the initial (non-transposed) matrix
    decomposed_D = [s_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(D.T, s_gates_as_bitstrings)]
    decomposed_S = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(S.T, hsh_gates_as_bitstrings)]
    decomposed_T = [s_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(T.T, s_gates_as_bitstrings)]
    decomposed_U = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(U.T, hsh_gates_as_bitstrings)]
    decomposed_V = [s_gates_as_bitstrings.index(gate) for gate in decompose_symmetric_matrix(V.T, s_gates_as_bitstrings)]

    product = np.eye(MATRIX_SIZE, dtype=int)
    decomposition_indices = list() # assume you have s_gates concatenated with hsh_gates - get the index in this list
    for i in decomposed_V:
        product = product @ s_gates[i] % 2
        decomposition_indices.append(i)
    for i in decomposed_U:
        product = product @ hsh_gates[i] % 2
        decomposition_indices.append(i + len(s_gates))
    for i in decomposed_T:
        product = product @ s_gates[i] % 2
        decomposition_indices.append(i)
    for i in decomposed_S:
        product = product @ hsh_gates[i] % 2
        decomposition_indices.append(i + len(s_gates))
    for i in decomposed_D:
        product = product @ s_gates[i] % 2
        decomposition_indices.append(i)

    if not np.array_equal(transposed_matrix.T, product):
        raise Exception("Wrong final decomposition for the matrix!")

    return decomposition_indices, len(decomposed_D) + len(decomposed_S) + len(decomposed_T) + len(decomposed_U) + len(decomposed_V)



def get_lowest_depth_decomposition(matrix: np.array, permutations: list, s_gates: list, hsh_gates: list) -> tuple:
    """
    Computes the lowest depth decomposition for a given matrix.
    It considers the decomposition of both the given matrix and its transpose, multiplied by each of the permutation matrices.
    Therefore, it takes the lowest depth option out of the 120 considered options.
    """
    min_decomposition = list()
    min_cnt = 51

    for permutation in permutations:
        decomposition, cnt = decompose_symplectic_matrix(permutation @ matrix % 2, s_gates, hsh_gates)
        if cnt < min_cnt:
            min_decomposition = decomposition
            min_cnt = cnt

        decomposition, cnt = decompose_transposed_symplectic_matrix((permutation @ matrix % 2).T, s_gates, hsh_gates)
        if cnt < min_cnt:
            min_decomposition = decomposition
            min_cnt = cnt

    return min_decomposition, min_cnt


if __name__ == "__main__":
    permutations = generate_permutation_matrices([np.array(sigma_r, dtype=int), np.array(sigma_s, dtype=int)])
    
    s_gates = generate_gates(permutations, s_like)
    h_gates = generate_gates(permutations, h_like)
    hsh_gates = generate_hsh_gates(h_gates, s_gates)

    print(f"s_gates = {s_gates}")
    print(f"hsh_gates = {hsh_gates}")

    for i in range(1000):
        print(i)
        decompose5(matrices[i])
        # print(f"------------matrix {i}------------")
        # min_decomposition, min_cnt = get_lowest_depth_decomposition(matrices[i], permutations, s_gates, hsh_gates)
        # with open("results/min_decomposition_ssd.txt", "a") as file:
        #     file.write(f"matrix {i}, decomposition {min_decomposition} \n")

        # with open("cnt_ssd.txt", "a") as file:
        #     file.write(f"{min_cnt}\n")




