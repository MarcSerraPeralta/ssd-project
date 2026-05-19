import numpy as np
import sympy as sp
from sympy import Matrix, Symbol, GF
# from sympy.polys.domains import SymmetricModularIntegerMod2
from sympy.polys.matrices.domainmatrix import DM
from sage.all import *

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

def is_symplectic(matrix: np.array) -> bool:
    d = len(matrix) // 2
    omega = create_omega(d)
    product = np.linalg.multi_dot([np.array(matrix).T, omega, matrix]) % 2
    return np.array_equal(product, omega)

def get_upper_left_block(matrix: np.array) -> np.array:
    d = len(matrix) // 2
    return matrix[:d, :d]

def get_upper_right_block(matrix: np.array) -> np.array:
    d = len(matrix) // 2
    return matrix[:d, d:]

def get_lower_left_block(matrix: np.array) -> np.array:
    d = len(matrix) // 2
    return matrix[d:, :d]

def get_diagonal_matrix(gamma: tuple, d: int) -> np.array:
    D = np.zeros((d, d))
    for i in range(d):
        if i in gamma:
            D[i][i] = 1
    return D

def get_companion_matrix(matrix: np.array) -> np.array:
    d = len(matrix)
    # matrix = DM(matrix, GF(2))
    print(f"matrix = {matrix}")
    
    # char_poly_coeffs = matrix.charpoly()
    # char_poly_coeffs.reverse()
    # char_poly_coeffs = char_poly_coeffs[:d]
    # print(f"char_poly_coeffs = {char_poly_coeffs}")
    
    # cols = []
    # for i in range(d - 1):
    #     col = np.zeros(d)
    #     col[i + 1] = 1
    #     cols.append(col)
    # cols.append(char_poly_coeffs)
    # print(f"cols = {cols}")
    
    # companion = np.column_stack(cols)
    # companion[companion == GF(2)(0)] = 0.0
    # companion[companion == GF(2)(1)] = 1.0

    matrix = Matrix(matrix)
    companion = matrix.rational_canonical_form()
    print(f"companion = {companion}")
    return companion

def factorize(matrix: np.array):
    d = len(matrix)
    # companion = get_companion_matrix(matrix)
    companion = np.array([
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 1, 1]
    ])
    x_symbols = sp.symbols(f'x0:{d}(0:{d})')
    X = sp.Matrix(d, d, x_symbols)
  
    system = X * matrix - companion * X
    equations = list(system)
    solutions = sp.solve(equations, x_symbols)
    print(f"solutions = {solutions}")






    # A = matrix
    # C = companion

    # # --- NEW: ENFORCE NON-ZERO CONSTRAINTS ---

    # # 1. Rebuild the matrix X using the parameterized solutions we found
    # # This replaces dependent variables with their free parameter counterparts (like x02, x12, etc.)
    # X_parameterized = X.subs(solutions)

    # # 2. Calculate what X*A actually looks like under this parameterization
    # # Note: Since XA = CX, checking XA != 0 automatically checks CX != 0
    # XA_parameterized = X_parameterized * A

    # # 3. Identify which variables are left acting as "free parameters" in our matrix
    # # We check which of the original x_symbols are still present in X_parameterized
    # free_parameters = [sym for sym in x_symbols if sym in X_parameterized.free_symbols]

    # print(f"Free parameters you can choose: {free_parameters}\n")

    # # 4. Enforce the non-zero constraint
    # # A matrix is the zero matrix if and only if EVERY entry is 0. 
    # # Therefore, to make XA != 0, at least ONE entry in XA_parameterized must be non-zero.
    # is_always_zero = True
    # valid_conditions = []

    # for entry in XA_parameterized:
    #     if entry != 0:
    #         is_always_zero = False
    #         valid_conditions.append(entry)

    # if is_always_zero:
    #     print("CRITICAL: Under the given system, X*A is FORCED to be the zero matrix.")
    #     print("No non-zero solution exists for these specific choices of A and C.")
    # else:
    #     print("To ensure X*A and C*X are NOT the zero matrix, pick your free parameters")
    #     print("such that at least one of these expressions does NOT evaluate to 0:")
    #     for cond in set(valid_conditions): # set() avoids printing duplicate expressions
    #         print(f" -> {cond} != 0")






    X = np.zeros((d, d))
    for i in range(d):
        for j in range(d):
            if sp.Symbol(f"x{i}{j}") not in solutions:
                X[i][j] = 1
            elif solutions[sp.Symbol(f"x{i}{j}")] != 0.0:
                X[i][j] = 1
    print(f"X = {X}")

    A = DM(matrix, GF(2))
    C = DM(companion, GF(2))
    X = DM(X, GF(2))

    print(f"X * A = {X * A}")
    print(f"C * X = {C * X}")
    if X.inv() * C * X != A:
        raise Exception("X^{-1} C X != A")

    return



def decompose(matrix: np.array) -> list:
    if not is_symplectic(matrix):
        raise Exception(f"the matrix {matrix} is not symplectic")
    
    d = len(matrix) // 2

    A = get_upper_left_block(matrix)
    print(f"A = {A}")

    _, gamma = DM(A.T, GF(2)).rref() 
    print(f"gamma = {gamma}")

    D = get_diagonal_matrix(gamma, d)
    print(f"D = {D}")

    D_block = np.block([[np.eye(d), D], [np.zeros((d, d)), np.eye(d)]])
    AB = np.linalg.multi_dot([D_block, matrix]) % 2
    print(f"AB = {AB}")

    A1 = get_upper_left_block(AB)
    B1 = get_upper_right_block(AB)
    A2 = get_lower_left_block(AB)
    print(f"A1 = {A1}")
    print(f"B1 = {B1}")
    print(f"A2 = {A2}")

    factorize(A1)
    




if __name__ == "__main__":
    print(f"h1 = \n {h1} \n")
    decompose(h1)