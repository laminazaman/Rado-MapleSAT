import z3
import time
def parse_z3_expr(expr_string, z3_vars):
    if isinstance(expr_string, str):
        return eval(expr_string, {}, z3_vars)
    elif isinstance(expr_string, z3.ExprRef):
        return expr_string
    elif isinstance(expr_string, int):
        return z3.IntVal(expr_string)
    raise ValueError(f"Unsupported expression type: {expr_string}")

def safe_div_constraint(tag, d_expr, x_str, z3_vars):
    x = z3_vars[x_str]
    d = parse_z3_expr(d_expr, z3_vars)
    k = z3.Int(f'k_{x_str}')
    if tag == 'divides':
        return [x == d * k, k > 0], [k]
    elif tag == 'not_divides':
        return [x != d * k], [k]
    else:
        raise ValueError(f"Unsupported tag: {tag}")

def prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr):
    # Core variables
    x1, x2, x3 = z3.Ints('x1 x2 x3')
    a = z3.Int('a')
    z3_vars = {'x1': x1, 'x2': x2, 'x3': x3, 'a': a}

    # Upper bound (symbolic)
    N = parse_z3_expr(upper_bound_expr, z3_vars)

    # Add range and divisibility conditions
    quantified_vars = [x1, x2, x3, a]
    constraints = []

    for var in ['x1', 'x2', 'x3']:
        x = z3_vars[var]
        constraints.append(z3.And(x >= 1, x <= N))

    for tag, d, x in div_tags:
        div_cons, k_vars = safe_div_constraint(tag, d, x, z3_vars)
        constraints.extend(div_cons)
        quantified_vars.extend(k_vars)

    quantified_vars = list(set(quantified_vars))  # remove duplicates

    # Final formula: ∀ vars, assumptions ⇒ ¬(constraints ∧ equation)
    solver = z3.Solver()
    solver.add(z3.ForAll(
        quantified_vars,
        z3.Implies(
            z3.And(*assumptions),
            z3.Not(z3.And(*(constraints + [equation])))
        )
    ))
    start = time.time()
    result = solver.check()
    end = time.time()
    return result, end-start, solver.model() if result == z3.sat else None


equation = z3.Int('a') * z3.Int('x1') + z3.Int('a') * z3.Int('x2') == (z3.Int('a') + 1) * z3.Int('x3')
assumptions = [z3.Int('a') >= 7, z3.Int('a') % 2 != 0]
upper_bound_expr = 'a**3 * (a + 1)'

# Case a
div_tags = [
    ('not_divides', 'a', 'x1'),
    ('not_divides', 'a', 'x2'),
    ('not_divides', 'a', 'x3'),
]
res, t, reason = prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr)
print('Case a:', res, reason, t)

# Case b
div_tags = [
    ('divides', 'a', 'x1'),
    ('divides', 'a', 'x2'),
    ('divides', 'a', 'x3'),
    ('not_divides', 'a**2', 'x1'),
    ('not_divides', 'a**2', 'x2'),
    ('not_divides', 'a**2', 'x3'),
]
res, t, reason = prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr)
print('Case b:', res, reason, t)

# Case c
div_tags = [
    ('divides', 'a**2', 'x1'),
    ('divides', 'a**2', 'x2'),
    ('not_divides', 'a', 'x3'),
]
res, t, reason = prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr)
print('Case c:', res, reason, t)

# Case d
div_tags = [
    ('divides', 'a**2', 'x1'),
    ('not_divides', 'a', 'x2'),
    ('divides', 'a**2', 'x3'),
]
res, t, reason = prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr)
print('Case d:', res, reason, t)

# Case e
div_tags = [
    ('not_divides', 'a', 'x1'),
    ('divides', 'a**2', 'x2'),
    ('divides', 'a**2', 'x3'),
]
res, t, reason = prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr)
print('Case e:', res, reason, t)

# Case f
div_tags = [
    ('divides', 'a**2', 'x1'),
    ('not_divides', 'a', 'x2'),
    ('not_divides', 'a', 'x3'),
]
res, t, reason = prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr)
print('Case f:', res, reason, t)

# Case g
div_tags = [
    ('not_divides', 'a', 'x1'),
    ('divides', 'a**2', 'x2'),
    ('not_divides', 'a', 'x3'),
]
res, t, reason = prove_no_integer_solution(equation, assumptions, div_tags, upper_bound_expr)
print('Case g:', res, reason, t)
