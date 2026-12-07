import numpy as np
import math
import sympy as sp
from sympy import Matrix, Symbol, GF
from sympy.polys.matrices.domainmatrix import DM

MATRIX_SIZE = 8
d = MATRIX_SIZE // 2

def get_bin_list_from_number(x: int, l: int) -> list:
    """
    Transforms number into a binary list.
    """
    result = []
    while x:
        result.append(x & 1)
        x = x >> 1
    while len(result) < l:
        result.append(0)
    return result

def generate_symmetric_matrix_from_number(x: int) -> np.array:
    """
    Generates a symmetric matrix from a number.
    """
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
    """
    Finds all d x d invertible symmetric matrices.
    """
    inv_matrices = list()
    for x in range(2 ** (d * (d + 1) // 2)):
        matrix = generate_symmetric_matrix_from_number(x)
        matrix_over_gf2 = DM(matrix, GF(2))
        if matrix_over_gf2.det() != 0:
            inv_matrices.append(matrix.astype(int))
    return inv_matrices

def add_inv_symm_matrices_to_file():
    """
    Adds all d x d invertible symmetric matrices to a .py file as a list of numpy arrays.
    """
    invertible_symmetric_matrices = find_all_invertible_symmetric_matrices()
    with open("inv_symm_matrices.py", "w") as f:
        f.write("import numpy as np\n\n")
        f.write("matrices = [\n")
        
        for M in invertible_symmetric_matrices:
            arr_str = np.array2string(M, separator=',', threshold=np.inf)
            f.write(f"    np.array({arr_str}),\n")
            
        f.write("]\n")


if __name__ == "__main__":
    add_inv_symm_matrices_to_file()