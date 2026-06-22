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

tau_0 = (11, 1, 7, 15, 4, 25, 6, 2, 27, 16, 24, 0, 14, 21, 12, 3, 9, 17, 26, 29, 28, 13, 22, 23, 10, 5, 18, 8, 20, 19)
# tau_0 = (0, 14, 2, 16, 24, 22, 20, 23, 21, 19, 10, 17, 12, 26, 1, 29, 3, 11, 27, 9, 6, 8, 5, 7, 4, 25, 13, 18, 28, 15) this is jochem's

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
    [0, 1, 2, 3, 4],
    [4, 5, 6, 7, 8],
    [7, 9, 10, 11, 12],
    [11, 13, 14, 15, 16],
    [15, 17, 18, 19, 1],
    [18, 2, 20, 24, 25],
    [20, 3, 5, 21, 26],
    [21, 6, 9, 27, 22],
    [22, 10, 13, 23, 28],
    [23, 14, 29, 17, 24],
    [29, 28, 27, 26, 25],
    [12, 0, 19, 8, 16] 
]


# z_stab_qubits = [
#     [23, 14, 29, 17, 24],
#     [18, 2, 20, 24, 25],
#     [0, 1, 2, 3, 4],
#     [12, 0, 19, 8, 16], 
#     [11, 13, 14, 15, 16],
#     [22, 10, 13, 23, 28],
#     [29, 28, 27, 26, 25],
#     [20, 3, 5, 21, 26],
#     [4, 5, 6, 7, 8],
#     [7, 9, 10, 11, 12],
#     [21, 6, 9, 27, 22],
#     [15, 17, 18, 19, 1],
# ]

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

def inverse(permutation: tuple) -> tuple:
    inv = [0 for _ in range(N)]
    for i, val in enumerate(permutation):
        inv[val] = i
    return tuple(inv)

def compose_permutations(p1: tuple, p2: tuple) -> tuple:
    return tuple(p1[p2[i]] for i in range(N))

def generate_group(generators: list) -> list:
    identity = tuple([i for i in range(N)])
    group = [identity]
    queue = [identity]
    while queue:
        current = queue.pop(0)
        for generator in generators:
            new_permutation = compose_permutations(generator, current)
            if new_permutation not in group:
                queue.append(new_permutation)
                group.append(new_permutation)
    return group

def tau_from_permutation(permutation: tuple) -> tuple:
    return compose_permutations(permutation, compose_permutations(tau_0, inverse(permutation)))

def generate_dualities(group: list) -> list:
    dualities = list()
    for permutation in group:
        tau = tau_from_permutation(permutation)
        if tau not in dualities:
            dualities.append(tau)
    return dualities

def generate_HS_dualities(dualities60: list, group120: list) -> list:
    HS_dualities = list()
    for permutation in group120:
        for tau in dualities60:
            if tau not in HS_dualities:
                HS_dualities.append(compose_permutations(permutation, compose_permutations(tau, inverse(permutation))))
    return HS_dualities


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

def get_correspondences_X_to_Z(dualities: set) -> dict:
    correspondences = {tau: [] for tau in dualities}
    for tau in dualities:
        for x_stab in x_stab_qubits:
            correspondences[tau].append(find_set_in_list_of_sets([tau[qubit] for qubit in x_stab], z_stab_qubits))
    return correspondences

def get_correspondences_Z_to_X(dualities: set) -> dict:
    correspondences = {tau: [] for tau in dualities}
    for tau in dualities:
        for z_stab in z_stab_qubits:
            correspondences[tau].append(find_set_in_list_of_sets([tau[qubit] for qubit in z_stab], x_stab_qubits))
    return correspondences

def get_qubits_H(tau: tuple) -> dict:
    map_qubits = {}
    for i in range(1, 31):
        if tau[i - 1] != i - 1:
            map_qubits |= {f"D{i}": f"D{tau[i - 1] + 1}"}  
        else:
            map_qubits |= {f"D{i}": None}
    return map_qubits

def get_stabilizers_H(correspondences: dict, tau: tuple) -> dict:
    mapping = correspondences[tau]
    map_stabs_H = {
        f"X{i}": {f"Z{mapping[i - 1] + 1}"} for i in range(1, 13)
    } | {
        f"Z{i}": {f"X{mapping.index(i - 1) + 1}"} for i in range(1, 13)
    }
    return map_stabs_H



def get_S_gates(tau: tuple) -> tuple:
    invariant_qubits = [i for i in range(30) if i == tau[i]]
    pairs = []
    # I checked that, for every tau, each x_stab has either 0 or 2 invariant qubits.
    for x_stab in x_stab_qubits:
        pair = [qubit for qubit in x_stab if qubit in invariant_qubits]
        if pair:
            pairs.append(pair)
    
    A = set()
    B = set()
    queue = [pairs[0]]
    checked = set()
    while queue:
        q1, q2 = queue.pop(0)
        if (q1, q2) in checked:
            continue
        checked.add((q1, q2))

        if q1 in A and q2 not in B:
            B.add(q2)
        elif q1 in B and q2 not in A:
            A.add(q2)
        elif q2 in A and q1 not in B:
            B.add(q1)
        elif q2 in B and q1 not in A:
            A.add(q1)
        elif q1 not in A and q1 not in B and q2 not in A and q2 not in B:
            A.add(q1)
            B.add(q2)

        for pair in pairs:
            q1x, q2x = pair
            if (q1x == q1 or q1x == q2 or q2x == q1 or q2x == q2) and ((q1x, q2x) not in checked) and ((q2x, q1x) not in checked):
                queue.append(pair)

    s_gates = {f"D{tau[qubit] + 1}" for qubit in A}
    s_dag_gates = {f"D{tau[qubit] + 1}" for qubit in B}
    return s_gates, s_dag_gates

def get_qubits_S(tau: tuple) -> dict:
    map_qubits = {}
    for i in range(1, 31):
        if tau[i - 1] != i - 1:
            map_qubits |= {f"D{i}": f"D{tau[i - 1] + 1}"}  
    return map_qubits

def get_stabilizers_S(correspondences: dict, tau: tuple) -> dict:
    mapping = correspondences[tau]
    map_stabs_S = {
        f"X{i}": {f"Z{mapping[i - 1] + 1}", f"X{i}"} for i in range(1, 13)
    } | {
        f"Z{i}": {f"Z{i}"} for i in range(1, 13)
    }
    return map_stabs_S



def get_HS_gates(tau: tuple) -> tuple:
    return get_S_gates(tau)

def get_qubits_HS(tau: tuple) -> dict:
    return get_qubits_S(tau)

def get_stabilizers_HS(correspondences: dict, tau: tuple) -> dict:
    mapping = correspondences[tau]
    map_stabs_HS = {
        f"X{i}": {f"X{i}"} for i in range(1, 13)
    } | {
        f"Z{i}": {f"X{mapping[i - 1] + 1}", f"Z{i}"} for i in range(1, 13)
    }
    return map_stabs_HS



if __name__ == "__main__":
    group60 = generate_group([r, s])
    group120 = generate_group([r, s, tau_0])
    dualities = generate_dualities(group60)
    HS_dualities = generate_HS_dualities(dualities, group120)

    print(f"dualities = {dualities}")
    print(f"HS_dualities = {HS_dualities}")

    # correspondences_X_to_Z = get_correspondences_X_to_Z(dualities)
    # correspondences_Z_to_X = get_correspondences_Z_to_X(HS_dualities)

    print(len(dualities))
    print(len(HS_dualities))
    for d in dualities:
        if d not in HS_dualities:
            print("A DIFFERENCE")


    # x_set = [set(x) for x in x_stab_qubits]
    # z_set = [set(z) for z in z_stab_qubits]

    # sa = permutation_as_mapping(a)
    # sb = permutation_as_mapping(b)
    # sc = permutation_as_mapping(c)
    # print("X STABS")
    # for x_stab in x_stab_qubits:
    #     if set([sc[qubit] for qubit in x_stab]) not in x_set:
    #         print([sc[qubit] for qubit in x_stab])
    
    # print("Z STABS")
    # for z_stab in z_stab_qubits:
    #     if set([sc[qubit] for qubit in z_stab]) not in z_set:
    #         print([sc[qubit] for qubit in z_stab])

    # print(r)
    # print(s)



    # for tau in HS_dualities:
    #     map_stabs_HS = get_stabilizers_HS(correspondences_Z_to_X, tau)
    #     print(map_stabs_HS)


    # swap_pairs = get_qubits_H(tau_from_permutation(tuple([i for i in range(N)])))
    # cz_pairs = get_qubits_S(tau_from_permutation(tuple([i for i in range(N)])))
    # print(swap_pairs)

    # map_stabs_H = get_stabilizers_H(correspondences_X_to_Z, tau_from_permutation(tuple([i for i in range(N)])))
    # print(map_stabs_H)
    # print("-------------")
    # map_stabs_S = get_stabilizers_S(correspondences_X_to_Z, tau_from_permutation(tuple([i for i in range(N)])))
    # print(map_stabs_S)
 
