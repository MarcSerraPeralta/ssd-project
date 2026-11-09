h_gates := [ 
    [ [0,0,0,0,1,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [1,0,0,0,0,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
    [ [1,0,0,0,0,0,0,0], [0,0,0,0,0,1,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,1,0,0,0,0,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
    [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,0,0,0,0,1,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,1,0,0,0,0,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
    [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,0,0,0,0,1], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,1,0,0,0,0] ] * One(GF(2)) 
];

s_gates := [ 
    [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [1,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
    [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,1,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
    [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,1,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
    [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,1,0,0,0,1] ] * One(GF(2)) 
];

cz_gates := [
    [[1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,1,0,0,1,0,0,0], [1,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1]] * One(GF(2)), # (1, 2)
    [[1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,1,0,1,0,0,0], [0,0,0,0,0,1,0,0], [1,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1]] * One(GF(2)), # (1, 3)
    [[1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,1,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [1,0,0,0,0,0,0,1]] * One(GF(2)), # (1, 4)
    
    [[1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,1,0,0,1,0,0], [0,1,0,0,0,0,1,0], [0,0,0,0,0,0,0,1]] * One(GF(2)), # (2, 3)
    [[1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,1,0,1,0,0], [0,0,0,0,0,0,1,0], [0,1,0,0,0,0,0,1]] * One(GF(2)), # (2, 4)
    
    [[1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,1,0,0,1,0], [0,0,1,0,0,0,0,1]] * One(GF(2)), # (3, 4)
];

swap_gates := [
    [[0,1,0,0,0,0,0,0], [1,0,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1]] * One(GF(2)), # (1, 2)
    [[1,0,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,0,1]] * One(GF(2)), # (2, 3)
    [[1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,0,1], [0,0,0,0,0,0,1,0]] * One(GF(2)), # (3, 4)
];

# gens_sc := Concatenation(h_gates, s_gates, cz_gates, swap_gates);



cx_gates := [];
cx_gates_pairs := [ # [i, j] means that a cx gate that is H[i] * CZ[j] * H[i]
    [1, 1], [1, 2], [1, 3], [2, 4], [2, 5], [3, 6], [2, 1], [3, 2], [4, 3], [3, 4], [4, 5], [4, 6]
];
for pair in cx_gates_pairs do
    Add(cx_gates, h_gates[pair[1]] * cz_gates[pair[2]] * h_gates[pair[1]]);
od;

xcx_gates := [];
xcx_gates_pairs := [ # [i, j, k] means an xcx gate that is H[i] * H[j] * CZ[k] * H[j] * H[i]
    [1, 2, 1], [1, 3, 2], [1, 4, 3], [2, 3, 4], [2, 4, 5], [3, 4, 6]
];
for pair in xcx_gates_pairs do
    Add(xcx_gates, h_gates[pair[1]] * h_gates[pair[2]] * cz_gates[pair[3]] * h_gates[pair[2]] * h_gates[pair[1]]);
od;

hsh_gates := [];
for i in [1..4] do
    Add(hsh_gates, h_gates[i] * s_gates[i] * h_gates[i]);
od;


gens_sc := swap_gates;
simultaneous_gates_pairs := [ # the list at index i represents the indeces of the 1-qubit gates that should be multiplied with the i-th 2-qubit gate
    [3, 4], [2, 4], [2, 3], [1, 4], [1, 3], [1, 2]
];
for i in [1..6] do
    for j in simultaneous_gates_pairs[i] do
        Add(gens_sc, s_gates[j] * cz_gates[i] * s_gates[j]);
        Add(gens_sc, hsh_gates[j] * cz_gates[i] * hsh_gates[j]);

        Add(gens_sc, s_gates[j] * cx_gates[i] * s_gates[j]);
        Add(gens_sc, hsh_gates[j] * cx_gates[i] * hsh_gates[j]);
        Add(gens_sc, s_gates[j] * cx_gates[i + 6] * s_gates[j]);
        Add(gens_sc, hsh_gates[j] * cx_gates[i + 6] * hsh_gates[j]);

        Add(gens_sc, s_gates[j] * xcx_gates[i] * s_gates[j]);
        Add(gens_sc, hsh_gates[j] * xcx_gates[i] * hsh_gates[j]);
    od;
od;
gens_sc := Concatenation(gens_sc, s_gates, hsh_gates, cz_gates, cx_gates, xcx_gates);


f := GF(2);
G := Sp(8, 2);

G_sc := Group(gens_sc);
SetSize(G_sc, 47377612800);
F_sc := FreeGroup(Length(gens_sc));

phi_sc := GroupHomomorphismByImages(F_sc, G_sc, GeneratorsOfGroup(F_sc), gens_sc);

# wts_sc := Concatenation(List([1..4], i -> 0), List([1..4], i -> 1), List([1..6], i -> 1), List([1..3], i -> 0));



n := 4;

S4 := SymmetricGroup(n);
elements := Elements(S4);

symplecticPerms := [];

for sig in elements do
    # Create the 4x4 permutation matrix P
    P_mat := PermutationMat(sig, n, f);
    
    # Create an 8x8 zero matrix over GF(2)
    M := NullMat(2*n, 2*n, f);
    
    # Manually fill the blocks: Top-Left and Bottom-Right
    # This avoids the BlockMatrix object type issues entirely
    for i in [1..n] do
        for j in [1..n] do
            M[i][j] := P_mat[i][j];         # X-sector permutation
            M[i+n][j+n] := P_mat[i][j];     # Z-sector permutation
        od;
    od;
    Add(symplecticPerms, M);
od;

Print("Successfully generated ", Size(symplecticPerms), " matrices.\n");







Read("auxiliary_files/random_matrices.g");
i := 0;
for M in matrices do
    Print("-------------------matrix ", i, " --------------------\n");
    min_cnt := 10000000000;
    min_decomposition := 0; 
    for perm in symplecticPerms do
        word_sc := PreImagesRepresentative(phi_sc, perm * M);
        letters := ShallowCopy(LetterRepAssocWord(word_sc));

        result := Identity(G_sc);
        for j in [1 .. Length(letters)] do
            if letters[j] < 0 then
                letters[j] := letters[j] * (-1);
            fi;
            result := result * gens_sc[letters[j]];
        od;
        if not result = perm * M then
            Error("The product is not equal to the given matrix");
        fi;

        # cnt := Number(letters, x -> AbsInt(x) = 5) + Number(letters, x -> AbsInt(x) = 6) + Number(letters, x -> AbsInt(x) = 7) + Number(letters, x -> AbsInt(x) = 8) + Number(letters, x -> AbsInt(x) = 9) + Number(letters, x -> AbsInt(x) = 10) + Number(letters, x -> AbsInt(x) = 11) + Number(letters, x -> AbsInt(x) = 12) + Number(letters, x -> AbsInt(x) = 13) + Number(letters, x -> AbsInt(x) = 14);
        cnt := Number(letters, x -> AbsInt(x) > 3);
        if cnt < min_cnt then
            min_cnt := cnt;
            min_decomposition := letters;
        fi;
        # count_sc := Minimum(count_sc, Number(letters_sc, x -> AbsInt(x) = 5) + Number(letters_sc, x -> AbsInt(x) = 6) + Number(letters_sc, x -> AbsInt(x) = 7) + Number(letters_sc, x -> AbsInt(x) = 8) + Number(letters_sc, x -> AbsInt(x) = 9) + Number(letters_sc, x -> AbsInt(x) = 10) + Number(letters_sc, x -> AbsInt(x) = 11) + Number(letters_sc, x -> AbsInt(x) = 12) + Number(letters_sc, x -> AbsInt(x) = 13) + Number(letters_sc, x -> AbsInt(x) = 14));
    od;
    AppendTo("results/min_decomposition_sc_xcx.txt", "matrix ", i, ", decomposition ", min_decomposition, "\n");
    AppendTo("results/cnt_sc_xcx.txt", min_cnt, "\n");
    i := i + 1;
od;








# AppendTo("random_matrices.py", "]\n");
# # AppendTo("random_matrices.txt", "\n-------------------------------\n");



# M := Random(G_ssd);


    # # Sanitize matrix entries so Python can parse them
    # clean_mat := List(M, row -> List(row, function(x)
    #     if IsFFE(x) then 
    #         return IntFFE(x); # Converts Finite Field elements to regular integers
    #     fi;
    #     return x; # Integers and Rationals (e.g., 2/3) will transfer perfectly
    # end));
    
    # # Append the matrix formatted cleanly as a NumPy array
    # AppendTo("random_matrices.py", "    np.array(", clean_mat, "),\n");
    


    # AppendTo("random_matrices.txt", "\n", M);