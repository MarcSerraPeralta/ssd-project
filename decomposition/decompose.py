# from sage.all import matrix as sage_matrix
# from sage.all import GF as sage_gf
import numpy as np

import math

import sympy as sp
from sympy import Matrix, Symbol, GF
from sympy.polys.matrices.domainmatrix import DM

from decomposition.auxiliary_files.random_matrices import matrices
from decomposition.auxiliary_files.inv_symm_matrices import matrices as invertible_symmetric_matrices
# from permutation_matrices import matrices as permutation_matrices
from sigma import h_like, s_like, sigma_r, sigma_s, solve_bit_string_addition

MATRIX_SIZE = 8
d = MATRIX_SIZE // 2

h1 = np.array([ [0,0,0,0,1,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [1,0,0,0,0,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ])

def create_omega(d: int) -> np.array:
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
    return np.array_equal((matrix.T @ omega @ matrix) % 2, omega)



def get_upper_left_block(matrix: np.array) -> np.array:
    return matrix[:d, :d]

def get_upper_right_block(matrix: np.array) -> np.array:
    return matrix[:d, d:]

def get_lower_left_block(matrix: np.array) -> np.array:
    return matrix[d:, :d]

def get_diagonal_matrix(gamma: tuple, d: int = d) -> np.array:
    D = np.zeros((d, d), dtype=int)
    for i in range(d):
        if i not in gamma:
            D[i][i] = 1
    return D

def factorize(matrix: np.array) -> tuple:
    transpose = DM(matrix.T, GF(2))
    matrix = DM(matrix, GF(2))
    for X in invertible_symmetric_matrices:
        X = DM(X, GF(2))
        if X.matmul(transpose).matmul(X.inv()) == matrix:
            return X, transpose.matmul(X.inv())
    raise Exception("Can't factorize A1! There is no symmetric invertible X!")



def decompose(matrix: np.array) -> tuple:
    if not is_symplectic(matrix):
        raise Exception(f"the matrix {matrix} is not symplectic")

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

    # verification
    S_block = np.block([[np.eye(d), np.zeros((d, d))], [S, np.eye(d)]])
    T_block = np.block([[np.eye(d), T], [np.zeros((d, d)), np.eye(d)]])
    U_block = np.block([[np.eye(d), np.zeros((d, d))], [U, np.eye(d)]])
    V_block = np.block([[np.eye(d), V], [np.zeros((d, d)), np.eye(d)]])

    if not np.array_equal((D_block @ S_block @ T_block @ U_block @ V_block) % 2, matrix):
        raise Exception("D, S, T, U, V don't result in the initial matrix!!!!!!1")
    
    return D, S, T, U, V

    



def generate_group(generators: list, start_matrix: np.array = np.eye(MATRIX_SIZE, dtype=int)) -> list:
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
    gates = list()
    for permutation in permutations:
        inverse = np.array(DM(permutation, GF(2)).inv().to_list(), dtype=int)
        gate = (permutation @ start_gate @ inverse) % 2
        if not any(np.array_equal(gate, x) for x in gates):
            gates.append(gate)
    return gates

def generate_hsh_gates(h_gates: list, s_gates: list) -> list:
    gates = list()
    for h_gate in h_gates:
        inverse = np.array(DM(h_gate, GF(2)).inv().to_list(), dtype=int)
        for s_gate in s_gates:
            gate = (h_gate @ s_gate @ inverse) % 2
            if not any(np.array_equal(gate, x) for x in gates):
                gates.append(gate)
    return gates

def matrix_to_bitstring(matrix: np.array) -> str:
    str = ""
    for i in range(d):
        for j in range(d):
            if matrix[i][j] == 0:
                str += "0"
            elif matrix[i][j] == 1:
                str += "1"
    return str

def decompose_triangular_matrix(matrix: np.array, gates_as_bitstrings: list) -> list:
    matrix_as_bitstring = matrix_to_bitstring(matrix)
    zero_bitstring = matrix_to_bitstring(np.zeros((d, d)))
    return solve_bit_string_addition(matrix_as_bitstring, zero_bitstring, gates_as_bitstrings)

def get_depth_for_symplectic_matrix(matrix: np.array, s_gates: list, hsh_gates: list) -> int:
    s_gates_as_bitstrings = [matrix_to_bitstring(get_lower_left_block(gate)) for gate in s_gates]
    hsh_gates_as_bitstrings = [matrix_to_bitstring(get_upper_right_block(gate)) for gate in hsh_gates]

    D, S, T, U, V = decompose(matrix)
    decomposed_D = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(D, hsh_gates_as_bitstrings)]
    decomposed_S = [s_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(S, s_gates_as_bitstrings)]
    decomposed_T = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(T, hsh_gates_as_bitstrings)]
    decomposed_U = [s_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(U, s_gates_as_bitstrings)]
    decomposed_V = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(V, hsh_gates_as_bitstrings)]

    product = np.eye(MATRIX_SIZE, dtype=int)
    for i in decomposed_D:
        product = product @ hsh_gates[i] % 2
    for i in decomposed_S:
        product = product @ s_gates[i] % 2
    for i in decomposed_T:
        product = product @ hsh_gates[i] % 2
    for i in decomposed_U:
        product = product @ s_gates[i] % 2
    for i in decomposed_V:
        product = product @ hsh_gates[i] % 2
    
    if not np.array_equal(matrix, product):
        print(f"matrix = {matrix}")
        print(F"product = {product}")
        raise Exception("Wrong final decomposition for the matrix!")

    return len(decomposed_D) + len(decomposed_S) + len(decomposed_T) + len(decomposed_U) + len(decomposed_V)

def get_depth_for_transposed_symplectic_matrix(transposed_matrix: np.array, s_gates: list, hsh_gates: list) -> int:
    s_gates_as_bitstrings = [matrix_to_bitstring(get_lower_left_block(gate)) for gate in s_gates]
    hsh_gates_as_bitstrings = [matrix_to_bitstring(get_upper_right_block(gate)) for gate in hsh_gates]

    D, S, T, U, V = decompose(transposed_matrix) 
    # from here, we return to the initial (non-transposed) matrix
    decomposed_D = [s_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(D.T, s_gates_as_bitstrings)]
    decomposed_S = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(S.T, hsh_gates_as_bitstrings)]
    decomposed_T = [s_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(T.T, s_gates_as_bitstrings)]
    decomposed_U = [hsh_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(U.T, hsh_gates_as_bitstrings)]
    decomposed_V = [s_gates_as_bitstrings.index(gate) for gate in decompose_triangular_matrix(V.T, s_gates_as_bitstrings)]

    product = np.eye(MATRIX_SIZE, dtype=int)
    for i in decomposed_V:
        product = product @ s_gates[i] % 2
    for i in decomposed_U:
        product = product @ hsh_gates[i] % 2
    for i in decomposed_T:
        product = product @ s_gates[i] % 2
    for i in decomposed_S:
        product = product @ hsh_gates[i] % 2
    for i in decomposed_D:
        product = product @ s_gates[i] % 2
    
    if not np.array_equal(transposed_matrix.T, product):
        print(f"matrix = {transposed_matrix.T}")
        print(F"product = {product}")
        raise Exception("Wrong final decomposition for the matrix!")

    return len(decomposed_D) + len(decomposed_S) + len(decomposed_T) + len(decomposed_U) + len(decomposed_V)


def get_lowest_depth_with_permutations(matrix: np.array, permutations: list, s_gates: list, hsh_gates: list) -> int:
    min_cnt = 51
    for permutation in permutations:
        min_cnt = min(min_cnt, get_depth_for_symplectic_matrix(permutation @ matrix % 2, s_gates, hsh_gates))
        min_cnt = min(min_cnt, get_depth_for_transposed_symplectic_matrix((permutation @ matrix % 2).T, s_gates, hsh_gates))
    return min_cnt


if __name__ == "__main__":
    permutations = generate_group([np.array(sigma_r, dtype=int), np.array(sigma_s, dtype=int)])
    
    s_gates = generate_gates(permutations, s_like)
    h_gates = generate_gates(permutations, h_like)
    hsh_gates = generate_hsh_gates(h_gates, s_gates)

    for i in range(300, 1000):
        print(f"------------matrix {i}------------")
        cnt = get_depth_for_symplectic_matrix(matrices[i], s_gates, hsh_gates)
        min_cnt = get_lowest_depth_with_permutations(matrices[i], permutations, s_gates, hsh_gates)
        # print(f"cnt = {cnt}")
        # print(f"min_cnt = {min_cnt}")

        with open("cnt_ssd.txt", "a") as file:
            file.write(f"{min_cnt}\n")




















    # frobenius = sage_matrix(sage_gf(2), matrix.tolist()).rational_form(subdivide=False)
    # frobenius = [list(row) for row in frobenius.rows()]
    # frobenius = np.array(frobenius, dtype=int)
    # print(f"frobenius = {frobenius}")
    # print(f"matrix = {matrix}")
    # x_symbols = sp.symbols(f'x0:{d}(0:{d})')
    # X = sp.Matrix(d, d, x_symbols)
  
    # system = matrix * X - X * transpose
    # equations = list(system)
    # solutions = sp.solve(equations, x_symbols, domain=GF(2))
    # print(f"solutions = {solutions}")

    # X_parameterized = X.subs(solutions).applyfunc(lambda e: -e if e.could_extract_minus_sign() else e)
    # print(f"X_parameterized = {X_parameterized}")

    # free_parameters = [sym for sym in x_symbols if sym in X_parameterized.free_symbols]
    # print(f"free_parameters = {free_parameters}\n")

    # X = find_invertible_X(X_parameterized, free_parameters)
    # print(f"X_invertible = {X}")

    # A = DM(matrix, GF(2))
    # C = DM(transpose, GF(2))
    # if X.matmul(C).matmul(X.inv()) != A:
    #     raise Exception("X.inv() * C * X != A")











# find all symmetric and invertible matrices and save them to a file
def get_bin_list_from_number(x: int, l: int) -> list:
    result = []
    while x:
        result.append(x & 1)
        x = x >> 1
    while len(result) < l:
        result.append(0)
    return result

def generate_symmetric_matrix_from_number(x: int) -> np.array:
    matrix = np.zeros((d, d))
    x_as_list = get_bin_list_from_number(x, d * (d + 1) // 2)
    cnt = 0
    for i in range(d):
        for j in range(i, d):
            matrix[i][j] = x_as_list[cnt]
            matrix[j][i] = x_as_list[cnt]
            cnt += 1
    return matrix

def find_all_invertible_symmetric_matrices() -> list:
    inv_matrices = list()
    for x in range(2 ** (d * (d + 1) // 2)):
        matrix = generate_symmetric_matrix_from_number(x)
        matrix_over_gf2 = DM(matrix, GF(2))
        if matrix_over_gf2.det() != 0:
            inv_matrices.append(matrix.astype(int))
    return inv_matrices

def add_inv_symm_matrices_to_file():
    invertible_symmetric_matrices = find_all_invertible_symmetric_matrices()
    with open("inv_symm_matrices.py", "w") as f:
        f.write("import numpy as np\n\n")
        f.write("matrices = [\n")
        
        # Convert each matrix to readable code and write it as a list element
        for M in invertible_symmetric_matrices:
            arr_str = np.array2string(M, separator=',', threshold=np.inf)
            f.write(f"    np.array({arr_str}),\n")
            
        f.write("]\n")











# use the solve AX = XC approach - assign values to symbols in X
def evaluate_parameterized_expression(expression: sp.symbols, free_parameters: list, param_values: list) -> int:
    for param in free_parameters:
        expression = expression.subs(param, param_values[free_parameters.index(param)])
    print(f"expression = {expression}")
    rounded_expression = round(expression)
    print(f"rounded_expression = {rounded_expression}")
    if not math.isclose(expression, rounded_expression, abs_tol=1e-9):
        return -1
    return rounded_expression % 2

def is_X_invertible_and_symmetric(X_parameterized: sp.Matrix, free_parameters: list, param_values: list) -> tuple:
    print("i check a new X!!!!!!!!")
    X = np.zeros((d, d), dtype=int)
    for i in range(d):
        for j in range(d):
            X[i][j] = evaluate_parameterized_expression(X_parameterized[i, j], free_parameters, param_values)
            print(f"expression after return = {X[i][j]}")
            if X[i][j] == -1:
                return False, False, X
    X = DM(X, GF(2))
    return X.det() != 0, X.transpose() == X, X 

def find_invertible_X(X_parameterized: sp.Matrix, free_parameters: list) -> DM:
    param_cnt = len(free_parameters)
    for x in range(2 ** param_cnt):
        param_values = get_bin_list_from_number(x, param_cnt)
        is_invertible, is_symmetric, X = is_X_invertible_and_symmetric(X_parameterized, free_parameters, param_values)
        if is_invertible and is_symmetric: 
            return X
    raise Exception("There is no invertible X.")


# do permutations of logical qubits - assume these permutations are free, and then we might get a better decomposition in S and HSH gates
def generate_permutation_matrices() -> list:
    permutation_matrices = list()
    P = np.zeros((d, d), dtype=int)
    for i in range(d):
        P[0][i] = 1

        for j in range(d):
            if j == i:
                continue
            P[1][j] = 1

            for k in range(d):
                if k == j or k == i:
                    continue
                P[2][k] = 1

                for t in range(d):
                    if t == k or t == j or t == i:
                        continue
                    P[3][t] = 1

                    permutation_matrices.append(np.block([[P, np.zeros((d, d))], [np.zeros((d, d)), P]]))

                    P[3][t] = 0

                P[2][k] = 0

            P[1][j] = 0

        P[0][i] = 0

    return permutation_matrices

def add_permutation_matrices_to_file():
    permutation_matrices = generate_permutation_matrices()
    with open("permutation_matrices.py", "w") as f:
        f.write("import numpy as np\n\n")
        f.write("matrices = [\n")
        
        # Convert each matrix to readable code and write it as a list element
        for M in permutation_matrices:
            arr_str = np.array2string(M, separator=',', threshold=np.inf)
            f.write(f"    np.array({arr_str}),\n")
            
        f.write("]\n")