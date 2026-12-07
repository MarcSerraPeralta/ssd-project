import numpy as np
from functools import reduce
from operator import xor


# THIS FILE IS USED TO DETERMINE THE CORRECT REDUCED MATRICES. IT IS NOT RELEVANT OTHERWISE. Ignore it for now.

 
def find_bit_string_sum(s_str, A_strs):
    # Convert strings to integers for fast XOR operations
    target = int(s_str, 2)
    A = []
    for x in A_strs:
        A.append((int(x, 2), x))

    basis = []

    for val, original in A:
        current_val = val
        current_components = [original]
        
        for (b_val, b_comp) in basis:
            # If the current value has the same highest bit as a basis element, XOR them
            if (current_val ^ b_val) < current_val:
                current_val ^= b_val
                # Track the components (XORing twice cancels out, so we use a symmetric difference)
                new_components = set(current_components) ^ set(b_comp)
                current_components = list(new_components)
        
        if current_val > 0:
            # Insert into basis and keep it sorted by highest bit
            basis.append((current_val, current_components))
            basis.sort(key=lambda x: x[0], reverse=True)

    # Now attempt to represent 'target' using the basis
    result_val = target
    result_strings = []

    for b_val, b_comp in basis:
        if (result_val ^ b_val) < result_val:
            result_val ^= b_val
            # XORing in the context of sets of strings means toggling their presence
            for s in b_comp:
                if s in result_strings:
                    result_strings.remove(s)
                else:
                    result_strings.append(s)

    if result_val == 0:
        return result_strings
    else:
        return None # No combination found

def bitstring_from_positions(positions: set):
    """
    Encodes a set of data qubits as a bitstring.
    """
    str = ""
    for i in range(1, 31):
        if i in positions:
            str += "1"
        else:
            str += "0"
    return str

def positions_from_bitstring(bs: str):
    """
    Decodes a bitstring into a set of data qubits.
    """
    positions = []
    for i, ch in enumerate(bs):
        if ch == "1":
            positions.append(i + 1)
    return positions


# These are the data qubits that each logical operator is composed of. Follows Broshuis qubit indexing.
z_log = [ 
    {},
    {1, 7, 9},
    {2, 12, 23},
    {3, 5, 19},
    {10, 16, 18},
    {21, 26, 30},
    {8, 25, 28, 21, 26, 30, 3, 5, 19, 2, 12, 23},
    {1, 7, 9, 10, 16, 18, 11, 17, 29},
    {1, 7, 9, 10, 16, 18, 11, 17, 29, 14, 20, 27}
]
x_log = [
    {},
    {1, 6, 11}, 
    {2, 8, 22}, 
    {4, 5, 25}, 
    {10, 13, 17},
    {24, 28, 30},
    {2, 8, 22, 4, 5, 25, 24, 28, 30, 12, 19, 26},
    {15, 20, 29},
    {1, 6, 11, 10, 13, 17, 9, 16, 27}
]

# When restricting the logical space to only 4 logical qubits, V_z and V_x tell us which old logicals compose the new ones.
V_z_paper = [
    [0, 1, 0, 0, 1, 0, 0, 0],
    [0, 1, 1, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 0, 1, 0],
    [1, 0, 0, 1, 0, 1, 1, 1]
]
V_z_email = [
    [0, 1, 1, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 1, 0, 0, 0],
    [1, 1, 0, 1, 0, 0, 1, 0],
    [0, 1, 0, 0, 0, 1, 0, 1]
]
V_z = V_z_paper

V_x_paper = [
    [0, 1, 1, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 1, 0, 0, 0],
    [1, 0, 0, 1, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 1, 1] 
]
V_x_email = [
    [0, 1, 1, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 1, 0, 0, 0],
    [1, 0, 0, 1, 0, 1, 1, 0],
    [1, 1, 0, 1, 0, 0, 0, 1] 
]
V_x = V_x_paper

# The logical operators of the reduced subspace, as sets of data qubits.
start_z_reduced = [{}] + [
    reduce(xor, [z_log[j + 1] for j in range(len(V_z[i])) if V_z[i][j] == 1]) for i in range(4)
]
start_x_reduced = [{}] + [
    reduce(xor, [x_log[j + 1] for j in range(len(V_x[i])) if V_x[i][j] == 1]) for i in range(4)
]

# The logical Z operators of the non-reduced subspace, as sets of qubits, after applying sigma_r.
start_z_sigma_r = [
    {},
    z_log[2] ^ z_log[3] ^ z_log[8],
    z_log[1] ^ z_log[3] ^ z_log[6] ^ z_log[8],
    z_log[1],
    z_log[5],
    z_log[4] ^ z_log[6] ^ z_log[7] ^ z_log[8],
    z_log[3] ^ z_log[4] ^ z_log[5] ^ z_log[6],
    z_log[1] ^ z_log[3] ^ z_log[5] ^ z_log[6],
    z_log[1] ^ z_log[3] ^ z_log[4] ^ z_log[8],
]
# The logical Z operators of the reduced subspace, as sets of qubits, after applying sigma_r.
start_z_reduced_sigma_r = [
    reduce(xor, [start_z_sigma_r[j + 1] for j in range(len(V_z[i])) if V_z[i][j] == 1]) for i in range(4)
]
# The logical X operators of the non-reduced subspace, as sets of qubits, after applying sigma_r.
start_x_sigma_r = [
    {},
    x_log[2],
    x_log[3] ^ x_log[6] ^ x_log[8],
    x_log[1] ^ x_log[4] ^ x_log[6],
    x_log[3] ^ x_log[5] ^ x_log[7] ^ x_log[8],
    x_log[7],
    x_log[2] ^ x_log[3] ^ x_log[4] ^ x_log[6],
    x_log[2] ^ x_log[4] ^ x_log[6] ^ x_log[7] ^ x_log[8],
    x_log[2] ^ x_log[3] ^ x_log[6] ^ x_log[7],
]
# The logical X operators of the reduced subspace, as sets of qubits, after applying sigma_r.
start_x_reduced_sigma_r = [
    reduce(xor, [start_x_sigma_r[j + 1] for j in range(len(V_x[i])) if V_x[i][j] == 1]) for i in range(4)
]

# Same as above for sigma_s.
start_z_sigma_s = [
    {},
    z_log[2] ^ z_log[3] ^ z_log[8],
    z_log[1],
    z_log[1] ^ z_log[2] ^ z_log[6] ^ z_log[8],
    z_log[5] ^ z_log[6] ^ z_log[7],
    z_log[4] ^ z_log[6] ^ z_log[7] ^ z_log[8],
    z_log[2] ^ z_log[5] ^ z_log[6] ^ z_log[7] ^ z_log[8],
    z_log[1] ^ z_log[2] ^ z_log[5] ^ z_log[7],
    z_log[1] ^ z_log[2] ^ z_log[7],
]
start_z_reduced_sigma_s = [
    reduce(xor, [start_z_sigma_s[j + 1] for j in range(len(V_z[i])) if V_z[i][j] == 1]) for i in range(4)
]
start_x_sigma_s = [
    {},
    x_log[3],
    x_log[1] ^ x_log[6] ^ x_log[7],
    x_log[2] ^ x_log[4] ^ x_log[6] ^ x_log[7] ^ x_log[8],
    x_log[3] ^ x_log[6] ^ x_log[8],
    x_log[4],
    x_log[2] ^ x_log[3] ^ x_log[6] ^ x_log[7],
    x_log[2] ^ x_log[5] ^ x_log[7] ^ x_log[8],
    x_log[4] ^ x_log[5] ^ x_log[7],
]
start_x_reduced_sigma_s = [
    reduce(xor, [start_x_sigma_s[j + 1] for j in range(len(V_x[i])) if V_x[i][j] == 1]) for i in range(4)
]


# The values above written as bitstrings.
start_z_reduced_strings = [bitstring_from_positions(positions) for positions in start_z_reduced]
start_x_reduced_strings = [bitstring_from_positions(positions) for positions in start_x_reduced]
start_z_reduced_sigma_r_strings = [bitstring_from_positions(positions) for positions in start_z_reduced_sigma_r]
start_x_reduced_sigma_r_strings = [bitstring_from_positions(positions) for positions in start_x_reduced_sigma_r]
start_z_reduced_sigma_s_strings = [bitstring_from_positions(positions) for positions in start_z_reduced_sigma_s]
start_x_reduced_sigma_s_strings = [bitstring_from_positions(positions) for positions in start_x_reduced_sigma_s]


# We know the reduced logical operators after applying each sigma as sets of qubits (and as sets of non-reduced logical operators).
# We want to know the reduced logical operators after applying each sigma as sets of reduced logical operators.
def solve_reduced_z(which_sigma: str):
    sigma_reduced = []
    for i in range(4):
        if which_sigma == "r":
            start = start_z_reduced_sigma_r_strings[i]
        elif which_sigma == "s":
            start = start_z_reduced_sigma_s_strings[i]
        
        print("----------------------------")
        # print(f"start: {positions_from_bitstring(start)}")
        # print(f"pieces to add:  {start_z_reduced}")
        solution = find_bit_string_sum(start, start_z_reduced_strings)
        if solution:
            used_logicals = [start_z_reduced.index(set(positions_from_bitstring(element))) for element in solution]
            print(f"Z_{i + 1} reduced, after sigma_{which_sigma}, is equal to the following Z_i reduced logicals before sigma_{which_sigma}: {used_logicals}")
            # print(f"The string {positions_from_bitstring(start)} is the XOR sum of: {[positions_from_bitstring(element) for element in solution]}")

            sigma_line = []
            for i in range(4):
                if (i + 1) in used_logicals:
                    sigma_line.append(1)
                else:
                    sigma_line.append(0)
            sigma_reduced.append(sigma_line)

            sd = set()
            for element in solution:
                sd = sd ^ set(positions_from_bitstring(element))
            # print(f"the result of the XOR sum (should be equal to the initial string): {sd}")
        else:
            print("No combination found.")
    return sigma_reduced
    
def solve_reduced_x(which_sigma: str):
    sigma_reduced = []
    for i in range(4):
        if which_sigma == "r":
            start = start_x_reduced_sigma_r_strings[i]
        elif which_sigma == "s":
            # CHANGE TO X
            start = start_x_reduced_sigma_s_strings[i]
        
        print("----------------------------")
        # print(f"start: {positions_from_bitstring(start)}")
        # print(f"pieces to add:  {start_z_reduced}")
        solution = find_bit_string_sum(start, start_x_reduced_strings)
        if solution:
            used_logicals = [start_x_reduced.index(set(positions_from_bitstring(element))) for element in solution]
            print(f"X_{i + 1} reduced, after sigma_{which_sigma}, is equal to the following X_i reduced logicals before sigma_{which_sigma}: {used_logicals}")
            # print(f"The string {positions_from_bitstring(start)} is the XOR sum of: {[positions_from_bitstring(element) for element in solution]}")

            sigma_line = []
            for i in range(4):
                if (i + 1) in used_logicals:
                    sigma_line.append(1)
                else:
                    sigma_line.append(0)
            sigma_reduced.append(sigma_line)

            sd = set()
            for element in solution:
                sd = sd ^ set(positions_from_bitstring(element))
            # print(f"the result of the XOR sum (should be equal to the initial string): {sd}")
        else:
            print("No combination found.")
    return sigma_reduced

def compute_inverse(matrix_data):
    try:
        # Convert input to a numpy array
        matrix = np.array(matrix_data)
        
        # Compute the multiplicative inverse of a matrix
        inverse = np.linalg.inv(matrix)
        return inverse
    
    except np.linalg.LinAlgError:
        # This happens if the matrix is singular (determinant is 0)
        return "Error: Matrix is singular and cannot be inverted."

def multiply_matrices(matrix_a, matrix_b):
    cols_b = list(zip(*matrix_b))
    return [[
            sum(a * b for a, b in zip(row_a, col_b)) % 2 
            for col_b in cols_b
        ]
        for row_a in matrix_a
    ]

def order_of_matrix(matrix: list) -> int:
    product = multiply_matrices(matrix, matrix)
    cnt = 2
    while product != matrix:
        product = multiply_matrices(product, matrix)
        cnt += 1
        for i in range(len(product)):
            for j in range(len(product[i])):
                product[i][j] = product[i][j] % 2
    return cnt


omega = [
    [0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 0]
]  

if __name__ == "__main__":
    s_s_z = solve_reduced_z("r")
    s_s_x = solve_reduced_x("r")

    print(s_s_z)
    print(s_s_x)
    # hl = [
    #     [0,1,0,0],
    #     [1,0,0,0],
    #     [0,0,1,1],
    #     [0,0,1,0]
    # ]
    # print(compute_inverse(hl))

    # s_r = [[1, 0, 0, 1], [1, 0, 1, 0], [1, 0, 0, 0], [1, 1, 0, 0]]
    # s_s = [[0, 0, 0, 1], [0, 0, 1, 1], [1, 0, 0, 1], [0, 1, 0, 1]]
    # print(compute_inverse(s_r))
    # # print(order_of_matrix(sigma_s))
    # matrices = [s_like, h_like, sigma_s, s_like, sigma_r, sigma_r, sigma_r, sigma_r, sigma_s, s_like, sigma_r, sigma_r, sigma_r, sigma_r, s_like, sigma_s, s_like, sigma_r, sigma_r, sigma_r, sigma_r, h_like, s_like, h_like]
    # matrices = [compute_inverse(sigma_r_paper), omega, sigma_r]
    # product = np.linalg.multi_dot(matrices)
    # for i in range(len(product)):
    #     for j in range(len(product[i])):
    #         product[i][j] = product[i][j] % 2
    # print(product)
    # print(compute_inverse(sigma_r))

    






























sigma_a = [
    0,   # Placeholder for index 0
    1,   # 1 is fixed
    3,   # (2, 3)
    2,   # (2, 3)
    5,   # (4, 5)
    4,   # (4, 5)
    8,   # (6, 8)
    9,   # (7, 9)
    6,   # (6, 8)
    7,   # (7, 9)
    13,  # (10, 13)
    14,  # (11, 14)
    15,  # (12, 15)
    10,  # (10, 13)
    11,  # (11, 14)
    12,  # (12, 15)
    19,  # (16, 19)
    17,  # 17 is fixed
    20,  # (18, 20)
    16,  # (16, 19)
    18,  # (18, 20)
    26,  # (21, 26)
    27,  # (22, 27)
    28,  # (23, 28)
    29,  # (24, 29)
    25,  # 25 is fixed
    21,  # (21, 26)
    22,  # (22, 27)
    23,  # (23, 28)
    24,  # (24, 29)
    30   # 30 is fixed
]
sigma_b = [
    0,   # Placeholder
    2,   # (1, 2)
    1,   # (1, 2)
    6,   # (3, 6)
    7,   # (4, 7)
    10,  # (5, 10)
    3,   # (3, 6)
    4,   # (4, 7)
    8,   # 8 is fixed
    16,  # (9, 16)
    5,   # (5, 10)
    17,  # (11, 17)
    12,  # 12 is fixed
    21,  # (13, 21)
    22,  # (14, 22)
    23,  # (15, 23)
    9,   # (9, 16)
    11,  # (11, 17)
    24,  # (18, 24)
    26,  # (19, 26)
    30,  # (20, 30)
    13,  # (13, 21)
    14,  # (14, 22)
    15,  # (15, 23)
    18,  # (18, 24)
    28,  # (25, 28)
    19,  # (19, 26)
    27,  # 27 is fixed
    25,  # (25, 28)
    29,  # 29 is fixed
    20   # (20, 30)
]
sigma_c = [
    0,   # Placeholder
    1,   # 1 is fixed
    4,   # (2, 4)
    5,   # (3, 5)
    2,   # (2, 4)
    3,   # (3, 5)
    11,  # (6, 11)
    12,  # (7, 12)
    14,  # (8, 14)
    15,  # (9, 15)
    18,  # (10, 18)
    6,   # (6, 11)
    7,   # (7, 12)
    20,  # (13, 20)
    8,   # (8, 14)
    9,   # (9, 15)
    16,  # 16 is fixed
    25,  # (17, 25)
    10,  # (10, 18)
    19,  # 19 is fixed
    13,  # (13, 20)
    27,  # (21, 27)
    26,  # (22, 26)
    29,  # (23, 29)
    28,  # (24, 28)
    17,  # (17, 25)
    22,  # (22, 26)
    21,  # (21, 27)
    24,  # (24, 28)
    23,  # (23, 29)
    30   # 30 is fixed
]

def solve_bit_string_addition(s_hex, g_hex, A_hex):
    # Convert hex/bit strings to integers
    s = int(s_hex, 2)
    g = int(g_hex, 2)
    target = s ^ g
    
    # We store pairs of (basis_vector, original_indices_used)
    basis = []
    
    for idx, a_str in enumerate(A_hex):
        val = int(a_str, 2)
        used_indices = {idx}
        
        # Standard Gaussian Elimination over GF(2)
        for b_val, b_indices in basis:
            # If XORing reduces the value, we do it to keep basis in echelon form
            if (val ^ b_val) < val:
                val ^= b_val
                used_indices ^= b_indices # Symmetric difference of sets
        
        if val > 0:
            # Insert and keep the basis sorted descending for the algorithm to work
            basis.append((val, used_indices))
            basis.sort(reverse=True, key=lambda x: x[0])

    # Now try to reconstruct the target using the basis
    result_val = target
    result_indices = set()
    
    for b_val, b_indices in basis:
        if (result_val ^ b_val) < result_val:
            result_val ^= b_val
            result_indices ^= b_indices
            
    if result_val == 0:
        return [A_hex[i] for i in result_indices]
    else:
        return None
   
z_checks = [
    {4, 1, 5, 14, 11},
    {1, 2, 3, 6, 8},
    {3, 9, 13, 17, 27},
    {9, 15, 23, 16, 29},
    {4, 12, 18, 25, 26},
    {6, 11, 16, 21, 27},
    {2, 7, 10, 17, 22},
    {5, 15, 20, 21, 25},
    {8, 14, 19, 22, 26},
    {7, 12, 19, 24, 28},
    {10, 13, 23, 28, 30},
    {18, 20, 24, 29, 30}
]
x_checks = [
    {1, 2, 4, 7, 12},
    {7, 9, 17, 24, 29},
    {4, 11, 16, 18, 29},
    {1, 3, 5, 9, 15},
    {12, 15, 23, 25, 28},
    {2, 6, 10, 16, 23},
    {5, 14, 19, 20, 24},
    {3, 8, 13, 19, 28},
    {6, 8, 21, 25, 26},
    {10, 18, 22, 26, 30},
    {13, 20, 21, 27, 30},
    {11, 14, 17, 22, 27}
]



start_z_sigma_a = [{sigma_a[i] for i in z} for z in z_log[1:]]
goal_z_sigma_a = [
    z_log[1],
    z_log[5] ^ z_log[6] ^ z_log[7],
    z_log[2] ^ z_log[3] ^ z_log[8],
    z_log[4] ^ z_log[6] ^ z_log[7] ^ z_log[8],
    z_log[5],
    z_log[1] ^ z_log[2] ^ z_log[7],
    z_log[1] ^ z_log[5] ^ z_log[7],
    z_log[2] ^ z_log[5] ^ z_log[6] ^ z_log[7] ^ z_log[8]
]

start_z_sigma_b = [{sigma_b[i] for i in z} for z in z_log[1:]]
goal_z_sigma_b = [
    z_log[2] ^ z_log[3] ^ z_log[8],
    z_log[1] ^ z_log[6] ^ z_log[7] ^ z_log[8],
    z_log[1] ^ z_log[4] ^ z_log[6],
    z_log[3] ^ z_log[5] ^ z_log[8],
    z_log[4] ^ z_log[6] ^ z_log[7] ^ z_log[8],
    z_log[2] ^ z_log[3] ^ z_log[5],
    z_log[1] ^ z_log[2] ^ z_log[4] ^ z_log[5] ^ z_log[7],
    z_log[1] ^ z_log[4] ^ z_log[7] ^ z_log[8]
]

start_z_sigma_c = [{sigma_c[i] for i in z} for z in z_log[1:]]
goal_z_sigma_c = [
    z_log[1] ^ z_log[6] ^ z_log[7] ^ z_log[8],
    z_log[3] ^ z_log[6] ^ z_log[7],
    z_log[3],
    z_log[4],
    z_log[2] ^ z_log[5] ^ z_log[8],
    z_log[2] ^ z_log[4] ^ z_log[7],
    z_log[3] ^ z_log[4] ^ z_log[7],
    z_log[2] ^ z_log[3] ^ z_log[6] ^ z_log[7] ^ z_log[8]
]

z_checks_strings = [bitstring_from_positions(positions) for positions in z_checks]
x_checks_strings = [bitstring_from_positions(positions) for positions in x_checks]


start_z_sigma_a_strings = [bitstring_from_positions(positions) for positions in start_z_sigma_a]
goal_z_sigma_a_strings = [bitstring_from_positions(positions) for positions in goal_z_sigma_a]

start_z_sigma_b_strings = [bitstring_from_positions(positions) for positions in start_z_sigma_b]
goal_z_sigma_b_strings = [bitstring_from_positions(positions) for positions in goal_z_sigma_b]

start_z_sigma_c_strings = [bitstring_from_positions(positions) for positions in start_z_sigma_c]
goal_z_sigma_c_strings = [bitstring_from_positions(positions) for positions in goal_z_sigma_c]

def solve_full(which_sigma: str):
    for i in range(8):
        if which_sigma == "a":
            start = start_z_sigma_a_strings[i]
            goal = goal_z_sigma_a_strings[i]
        elif which_sigma == "b":
            start = start_z_sigma_b_strings[i]
            goal = goal_z_sigma_b_strings[i]
        elif which_sigma == "c":
            start = start_z_sigma_c_strings[i]
            goal = goal_z_sigma_c_strings[i]
        
        print("----------------------------")
        print(f"start: {start}")
        print(f"goal:  {goal}")
        # Checks if the start and goal are equivalent (= related through a sum of checks).
        solution = solve_bit_string_addition(start, goal, z_checks_strings)
        if solution:
            print(f"Success! Add these strings to '{start}' to get '{goal}':")
            print(solution)
        elif start == goal:
            print("The start is the same as the goal.")
        else:
            print("No combination of strings in A can reach the goal.")