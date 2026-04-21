from logical_gates_def import identity, h_like, s_like, sigma_r, sigma_s

def multiply_matrices(matrix_a, matrix_b):
    # Use zip(*matrix_b) to get the columns of matrix_b
    cols_b = list(zip(*matrix_b))
    
    return tuple(
        tuple(
            sum(a * b for a, b in zip(row_a, col_b)) % 2 # Added % 2 for Symplectic math
            for col_b in cols_b
        )
        for row_a in matrix_a
    )
ans = multiply_matrices(s_like, h_like)
for line in ans:
    print(line)