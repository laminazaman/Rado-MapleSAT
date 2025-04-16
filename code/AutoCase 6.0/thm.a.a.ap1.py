import sympy as sp
from filtered_interval import FilteredInterval
from filtered_intervals_colour_case_prover import FilteredIntervalsColorCaseProver

# Define symbolic variables
a, i, j, k = sp.symbols('a i j k', integer=True, positive=True)
x_1, x_2, x_3 = sp.symbols('x_1 x_2 x_3', integer=True)
#assumptions = [a >= 7, sp.Eq(sp.Mod(a, 2), 1, evaluate=False)]  # The result holds for odd positive integers
assumptions = [a >= 7, ('prime', a)]  

# Define the target endpoint
n = a**3 * (a + 1) - 1

# Create the prover instance
ccp = FilteredIntervalsColorCaseProver()
ccp.set_statement("Theorem for E(3, 0; a, a, a+1).")
ccp.set_equation([a, a, a + 1])
ccp.set_assumptions(assumptions)

# -- Filtered intervals --

# D_1: {A}_0(a)
D_1 = FilteredInterval([a])
D_1.set_bounds(1, n)
D_1.add_must_divide(a)
D_1.add_must_not_divide(a**2)
ccp.add_interval("D_1", D_1)

# B_1: A^r_2(a) part 1 → S_0(a)
B_1 = FilteredInterval([a])
B_1.set_bounds(a**4 + a**2, a**4 + a**3 - a**2)
B_1.add_must_divide(a**2)
B_1.set_format_expression(a**4 + i * a**2, [i])
B_1.set_format_ranges({i: (1, a - 1)})
ccp.add_interval("B_1", B_1)

# B_2: A^r_2(a) part 2 → S_1(a)
B_2 = FilteredInterval([a])
B_2.set_bounds(a**3, a**2 * (a**2 - 3) / 2)
B_2.add_must_divide(a**2)
B_2.set_format_expression(i * a**3 + j * a**2, [i, j])
B_2.set_format_ranges({i: (1, (a - 1)//2), j: (0, i - 1)})
ccp.add_interval("B_2", B_2)

# B_3: A^r_2(a) part 3 → S_2(a)
B_3 = FilteredInterval([a])
B_3.set_bounds(a**3 * (a+1)/2, a**4 - a**2)
B_3.add_must_divide(a**2)
B_3.set_format_expression(i * a**3 + j * a**2, [i, j])
B_3.set_format_ranges({i: ((a + 1)//2, a - 1), j: (0, i)})
ccp.add_interval("B_3", B_3)

# R_1: A^r_1(a) = S(a) \ B_r(a)
R_1 = FilteredInterval([a])
R_1.set_bounds(1, n)
R_1.add_must_divide(a**2)
R_1.set_format_expression(i * a**3 + j * a**2, [i, j])

R_1.set_excluded_intervals([B_1, B_2, B_3])

ccp.add_interval("R_1", R_1)


# B_4: A^l_2(a) → B_ℓ
B_4 = FilteredInterval([a])
B_4.set_bounds(1, n)
B_4.add_must_not_divide(a)
B_4.set_format_expression(i * a * (a + 1) + a * j + k, [i, j, k])
B_4.set_format_ranges({
    i: (0, a**2 - 2),
    j: (0, a),
    k: (1, 2 * (j // 2))
})
ccp.add_interval("B_4", B_4)


# --- Edge Case for i = a^2 - 1 in B_4 ---
B_4e = FilteredInterval([a])
B_4e.set_bounds(1, n)
B_4e.add_must_not_divide(a)
B_4e.set_format_expression(i * a * (a + 1) - 1 + a * j + k, [i, j, k])
B_4e.set_format_ranges({
    i: (a**2 - 1, a**2 - 1),
    j: (0, a),
    k: (1, 2 * (j // 2))
})

ccp.add_interval("B_4e", B_4e)

# R_2: A^l_1(a) → R_ℓ
R_2 = FilteredInterval([a])
R_2.set_bounds(1, n)
R_2.add_must_not_divide(a)
R_2.set_format_expression(i * a * (a + 1) + a * j + k, [i, j, k])
R_2.set_format_ranges({
    i: (0, a**2 - 2),
    j: (0, a),
    k: (2 * (j // 2) + 1, a - 1)
})
ccp.add_interval("R_2", R_2)

# --- Edge Case for i = a^2 - 1 in R_2 ---
R_2e = FilteredInterval([a])
R_2e.set_bounds(1, n)
R_2e.add_must_not_divide(a)
R_2e.set_format_expression(i * a * (a + 1) - 1 + a * j + k, [i, j, k])
R_2e.set_format_ranges({
    i: (a**2 - 1, a**2 - 1),
    j: (0, a),
    k: (2 * (j // 2) + 1, a - 1)
})

ccp.add_interval("R_2e", R_2e)

# -- Colouring --
ccp.add_intervals_to_colour(0, ["D_1"])
ccp.add_intervals_to_colour(2, ["B_1", "B_2", "B_3", "B_4", "B_4e"])
ccp.add_intervals_to_colour(1, ["R_1", "R_2", "R_2e"])

# -- Add contradiction lemmas --
ccp.add_contradiction_lemma([('not_divides', a, x_1), ('not_divides', a, x_2), ('not_divides', a, x_3)])
ccp.add_contradiction_lemma([
    ('divides', a, x_1), ('divides', a, x_2), ('divides', a, x_3),
    ('not_divides', a**2, x_1), ('not_divides', a**2, x_2), ('not_divides', a**2, x_3),
    ])
ccp.add_contradiction_lemma([('divides', a**2, x_1), ('not_divides', a, x_2), ('divides', a**2, x_3)])
ccp.add_contradiction_lemma([('divides', a**2, x_1), ('divides', a**2, x_2), ('divides', a**2, x_3)])
ccp.add_contradiction_lemma([('divides', a**2, x_1), ('divides', a**2, x_2), ('not_divides', a, x_3)])
ccp.add_contradiction_lemma([('divides', a**2, x_1), ('not_divides', a, x_2), ('not_divides', a, x_3)])
ccp.add_contradiction_lemma([('not_divides', a, x_1), ('divides', a**2, x_2), ('divides', a**2, x_3)])
ccp.add_contradiction_lemma([('not_divides', a, x_1), ('divides', a**2, x_2), ('not_divides', a, x_3)])

# -- Run prover --
cases = ccp.generate_cases(n)
ccp.generate_proof(cases)
