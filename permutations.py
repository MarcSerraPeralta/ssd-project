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

if __name__ == "__main__":
    # generators = [
    #     permutation_as_mapping(a),
    #     permutation_as_mapping(b),
    #     permutation_as_mapping(c)
    # ]
    generators = [r, s]
    group = generate_group(generators)
    print(len(group))
