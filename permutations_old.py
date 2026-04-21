breuck_to_jochem_qubits = {
    1: 24,
    2: 20,
    3: 23,
    4: 2,
    5: 14,
    6: 21,
    7: 18,
    8: 22,
    9: 17,
    10: 5,
    11: 0,
    12: 25,
    13: 10,
    14: 16,
    15: 29,
    16: 3,
    17: 19,
    18: 4,
    19: 13,
    20: 11,
    21: 9,
    22: 8,
    23: 26,
    24: 15,
    25: 27,
    26: 6,
    27: 12,
    28: 28,
    29: 1,
    30: 7
}

tau_0 = (
        (0, 0),
        (1, 14),
        (2, 2),
        (3, 16),
        (4, 24),
        (5, 22),
        (6, 20),
        (7, 23),
        (8, 21),
        (9, 19),
        (10, 10),
        (11, 17),
        (12, 12),
        (13, 26),
        (15, 29),
        (18, 27),
        (25, 25),
        (28, 28)
    )

x_stab_qubits = [
    [20, 8, 5, 19, 18],  
    [0, 9, 12, 21, 3], 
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
    [23, 14, 29, 17, 24],
    [18, 2, 20, 24, 25],
    [0, 1, 2, 3, 4],
    [12, 0, 19, 8, 16],
    [11, 13, 14, 15, 16],
    [22, 10, 13, 23, 28],
    [29, 28, 27, 26, 25],
    [20, 3, 5, 21, 26],
    [4, 5, 6, 7, 8],
    [7, 9, 10, 11, 12],
    [21, 6, 9, 27, 22],
    [15, 17, 18, 19, 1]
]

def find_set_in_list_of_sets(to_find: list, to_search_in: list):
    for index, check in enumerate(to_search_in):
        if set(to_find) == set(check):
            return index
    raise Exception("didn't find a nice equivalent of your stabilizer")

N = 30

def permutation_as_mapping(permutation: tuple) -> tuple:
    mapping = list(range(N))
    for cycle in permutation:
        e1, e2 = cycle
        mapping[e1], mapping[e2] = mapping[e2], mapping[e1]
    return tuple(mapping)

def compose_permutations(p1: tuple, p2: tuple) -> tuple:
    return tuple(p1[p2[i]] for i in range(N))

def generate_group(generators: list) -> set:
    identity = tuple([i for i in range(N)])
    group = {identity}
    queue = [identity]
    while queue:
        current = queue.pop(0)
        for generator in generators:
            new_permutation = compose_permutations(generator, current)
            if new_permutation not in group:
                queue.append(new_permutation)
                group.add(new_permutation)
    return group


a = (
    (20, 23),
    (2, 14),
    (21, 22),
    (18, 17),
    (5, 10),
    (0, 16),
    (25, 29),
    (3, 13),
    (4, 11),
    (9, 6),
    (8, 12),
    (26, 28),
    (15, 1)
)
b = (
    (24, 20),
    (23, 21),
    (2, 18),
    (14, 5),
    (17, 3),
    (0, 19),
    (10, 9),
    (16, 8),
    (29, 26),
    (4, 15),
    (13, 6),
    (11, 7),
    (27, 28)
)
c = (
    (20, 2),
    (23, 14),
    (21, 0),
    (18, 25),
    (22, 16),
    (17, 29),
    (5, 4),
    (10, 11),
    (19, 27),
    (9, 12),
    (8, 6),
    (26, 1),
    (15, 28)
)
r = compose_permutations(permutation_as_mapping(a), permutation_as_mapping(b))
s = compose_permutations(permutation_as_mapping(b), permutation_as_mapping(c))

def get_correspondences() -> dict:
    generators = [r, s]
    group = generate_group(generators)
    correspondences = {permutation: [] for permutation in group}
    for permutation in group:
        tau_i = compose_permutations(permutation, compose_permutations(permutation_as_mapping(tau_0), permutation))
        for x_stab in x_stab_qubits:
            correspondences[permutation].append(find_set_in_list_of_sets([tau_i[qubit] for qubit in x_stab], z_stab_qubits))
        # if permutation == tuple([i for i in range(N)]):
        #     print(correspondences[permutation])
    return correspondences

def get_qubits(permutation: tuple) -> dict:
    tau_i = compose_permutations(permutation, compose_permutations(permutation_as_mapping(tau_0), permutation))
    map_qubits = {f"D{i}": {f"D{tau_i[i - 1] + 1}"} for i in range(1, 31)}
    return map_qubits

def get_stabilizers_H(correspondences: dict, permutation: tuple) -> dict:
    mapping = correspondences[permutation]
    map_stabs_H = {
        f"X{i}": {f"Z{mapping[i - 1] + 1}"} for i in range(1, 13)
    } | {
        f"Z{i}": {f"X{mapping.index(i - 1) + 1}"} for i in range(1, 13)
    }
    return map_stabs_H

def get_stabilizers_S(correspondences: dict, permutation: tuple) -> dict:
    mapping = correspondences[permutation]
    map_stabs_S = {
        f"X{i}": {f"Z{mapping[i - 1] + 1}", f"X{i}"} for i in range(1, 13)
    } | {
        f"Z{i}": {f"Z{i}"} for i in range(1, 13)
    }
    return map_stabs_S

if __name__ == "__main__":
    correspondences = get_correspondences()
    map_stabs_H = get_stabilizers_H(correspondences, tuple([i for i in range(N)]))
    map_stabs_S = get_stabilizers_S(correspondences, tuple([i for i in range(N)]))
    map_qubits = get_qubits(tuple([i for i in range(N)]))
    print(map_qubits)
    

    
