h_like := [
    [0, 0, 0, 0,   1, 0, 0, 0],
    [0, 0, 0, 0,   0, 1, 0, 0],
    [0, 0, 0, 0,   0, 0, 0, 1],
    [0, 0, 0, 0,   0, 0, 1, 1],

    [1, 0, 0, 0,   0, 0, 0, 0],
    [0, 1, 0, 0,   0, 0, 0, 0],
    [0, 0, 1, 1,   0, 0, 0, 0],
    [0, 0, 1, 0,   0, 0, 0, 0],
];

s_like := [
    [1, 0, 0, 0,   0, 0, 0, 0],
    [0, 1, 0, 0,   0, 0, 0, 0],
    [0, 0, 1, 0,   0, 0, 0, 0],
    [0, 0, 0, 1,   0, 0, 0, 0],

    [1, 0, 0, 0,   1, 0, 0, 0],
    [0, 1, 0, 0,   0, 1, 0, 0],
    [0, 0, 1, 1,   0, 0, 1, 0],
    [0, 0, 1, 0,   0, 0, 0, 1],
];

sigma_r := [
    [1, 0, 1, 0,   0, 0, 0, 0],
    [1, 0, 1, 1,   0, 0, 0, 0],
    [0, 1, 0, 1,   0, 0, 0, 0],
    [1, 0, 0, 0,   0, 0, 0, 0],

    [0, 0, 0, 0,   0, 1, 1, 1],
    [0, 0, 0, 0,   0, 1, 0, 1],
    [0, 0, 0, 0,   0, 1, 0, 0],
    [0, 0, 0, 0,   1, 0, 1, 0],
];

sigma_s := [
    [0, 0, 0, 1,   0, 0, 0, 0],
    [1, 1, 1, 1,   0, 0, 0, 0],
    [0, 1, 0, 1,   0, 0, 0, 0],
    [1, 1, 0, 0,   0, 0, 0, 0],

    [0, 0, 0, 0,   1, 1, 1, 1],
    [0, 0, 0, 0,   0, 0, 1, 0],
    [0, 0, 0, 0,   1, 1, 0, 0],
    [0, 0, 0, 0,   1, 0, 1, 0],
];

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

cnot_gates := [
    [ # Control 1
        [ [1,1,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,1,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,1,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,1,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,0,1,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,1,0,0,1] ] * One(GF(2))
    ],
    [ # Control 2
        [ [1,0,0,0,0,0,0,0], [1,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,1,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,0,0,0,0,0,0], [0,1,1,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,1,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,0,0,0,0,0,0], [0,1,0,1,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,1,0,1] ] * One(GF(2))
    ],
    [ # Control 3
        [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [1,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,1,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,1,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,1,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,1,0,0,0,0], [0,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,1,1] ] * One(GF(2))
    ],
    [ # Control 4
        [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [1,0,0,1,0,0,0,0], [0,0,0,0,1,0,0,1], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,1,0,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,1], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ] * One(GF(2)),
        [ [1,0,0,0,0,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,1,1,0,0,0,0], [0,0,0,0,1,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,1], [0,0,0,0,0,0,0,1] ] * One(GF(2))
    ]
];



# 1. Define the Field
f := GF(2);

# 2. Define your 4 generators (replace these placeholders with your actual matrices)
g1 := h_like;; # Your 16x16 matrix 1
g2 := s_like;; # Your 16x16 matrix 2
g3 := sigma_r;; # Your 16x16 matrix 3
g4 := sigma_s;; # Your 16x16 matrix 4

M := [ [0,0,0,0,1,0,0,0], [0,1,0,0,0,0,0,0], [0,0,1,0,0,0,0,0], [0,0,0,1,0,0,0,0], [1,0,0,0,0,0,0,0], [0,0,0,0,0,1,0,0], [0,0,0,0,0,0,1,0], [0,0,0,0,0,0,0,1] ];








# 1. Load the necessary package
# LoadPackage("kbmag");

# 2. Define the Field and your Matrices
# f := GF(2);
# Replace these placeholders with your actual 16x16 matrices
gens := [g1, g2, g3, g4]; 
gens := List(gens, m -> m * One(f)); 
M_fixed := M * One(f);

# 3. Define the Group
G := Group(gens);
SetSize(G, 47377612800); # Help GAP by providing the known Sp(8,2) size

# 4. Define Weights to penalize g3
# Format: [weight_g1, weight_g2, weight_g3, weight_g4]
# We give g3 a massive weight (e.g., 100) compared to others (1)
# This forces the search algorithm to prefer any path that avoids g3.
wts := [1, 100, 1, 1]; # s_like gate gets largest weight

# 5. Create a Free Group for the word representation
F := FreeGroup(Length(gens));

# 6. Perform Weighted Factorization
# The 'Factorization' command with 'weights' performs a search 
# biased against g3. We use the 'maxlength' to prevent infinite loops 
# if M is not in G.
Print("Starting weighted decomposition... this may take a moment.\n");

word_info := Factorization(G, M_fixed : weights := wts);

if word_info = fail then
    Print("Decomposition failed. Ensure M is in the group and the form matches.\n");
else
    # 7. Convert the result into a readable word in your 4 generators
    # Factorization returns a word in the 'abstract' generators of G
    phi := GroupHomomorphismByImages(F, G, GeneratorsOfGroup(F), gens);
    
    # This 'word' uses f1, f2, f3, f4 corresponding to g1, g2, g3, g4
    Print("Decomposition found:\n", word_info, "\n");
    
#     # Verify the result
#     if M_fixed = MappedWord(word_info, GeneratorsOfGroup(F), gens) then
#         Print("Verification successful: The word correctly maps to M.\n");
#     fi;
fi;


















# # Convert them to GAP matrix objects over GF(2)
# gens := List([g1, g2, g3, g4], m -> Immutable(m * One(f)));

# # 3. Create the group
# G := Group(gens); # 47377612800
# Print(Size(G));

# # simp := Sp(8, 2);
# # Print(Size(simp));

# # Create a Free Group with 4 generators
# F := FreeGroup(4);

# # Create the homomorphism: F -> G
# # This maps F.1 -> g1, F.2 -> g2, etc.
# phi := GroupHomomorphismByImages(F, G, GeneratorsOfGroup(F), gens);

# # Your target matrix M (ensure it's over GF(2))
# # M := M * One(f); 

# for gates in cnot_gates do
#         for gate in gates do
#                 # Find the word
#                 word := PreImagesRepresentative(phi, gate);

#                 # We create a mapping specifically for "positive" words
#                 # Note: This is computationally expensive for Sp(8,2)
#                 # word := Factorization(G, M : famp := gens);

#                 # Print the result
#                 Print(word, "\n");
#         od;
# od;