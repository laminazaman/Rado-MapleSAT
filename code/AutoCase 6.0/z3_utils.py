import z3
import pprint

def safe_divisibility_constraints_z3(tag, d_expr, x_str, z3_vars):
    x_z3 = z3_vars[x_str]
    d_z3 = parse_z3_expr(d_expr, z3_vars)

    constraints = []
    if tag == 'divides':
        k = z3.Int(f'k_{x_str}')
        constraints.append(x_z3 <= d_z3 * k)
        constraints.append(x_z3 >= d_z3 * k)
        constraints.append(k >= 1) 
        
    elif tag == 'not_divides':
        k = z3.Int(f'k_{x_str}')
        r = z3.Int(f'r_{x_str}')
        constraints.append(x_z3 == d_z3 * k + r)
        constraints.append(k >= 1)
        constraints.append(r >= 1)
        constraints.append(k < d_z3)
        constraints.append(r < d_z3)
    else:
        raise ValueError(f"Unsupported tag: {tag}")
    return constraints


def parse_z3_expr(expr_string, z3_vars):
    if isinstance(expr_string, str):
        if '**' in expr_string:
            base, exp = expr_string.split('**')
            base = base.strip()
            exp = int(exp.strip())
            if base in z3_vars:
                return z3_vars[base] ** exp
            else:
                raise ValueError(f"Unknown base variable: {base}")
        elif expr_string.isdigit():
            return z3.IntVal(int(expr_string))
        elif expr_string in z3_vars:
            return z3_vars[expr_string]
        else:
            raise ValueError(f"Unsupported expression: {expr_string}")
    elif isinstance(expr_string, z3.ExprRef):
        return expr_string
    elif isinstance(expr_string, int):
        return z3.IntVal(expr_string)
    else:
        raise ValueError(f"Unexpected type for expr: {type(expr_string)}")


def prove_integrality_contradiction_z3(div_tags, equation_coeffs=(1, 1, -1)):
    # Define Z3 variables
    a = z3.Int('a')
    x1, x2, x3 = z3.Ints('x_1 x_2 x_3')
    z3_vars = {
        'a': a,
        'x_1': x1,
        'x_2': x2,
        'x_3': x3
    }

    # Equation: a*x1 + a*x2 = (a+1)*x3
    lhs = equation_coeffs[0] * x1 + equation_coeffs[1] * x2
    rhs = equation_coeffs[2] * x3
    eq = lhs == rhs

    # Add base assumptions
    solver = z3.Solver()
    all_cons = [
        eq,
        a >= 7, a % 2 != 0,
        x1 >= 1, x2 >= 1, x3 >= 1,
        x1 <= a**3 * (a + 1)-1,
        x2 <= a**3 * (a + 1)-1,
        x3 <= a**3 * (a + 1)-1,
        lhs % equation_coeffs[2] == 0
    ]

    # Add divisibility constraints
    for tag, d_expr, x_str in div_tags:
        constraints = safe_divisibility_constraints_z3(tag, d_expr, x_str, z3_vars)
        all_cons.extend(constraints)
    pprint.pprint(all_cons)
    for c in all_cons:
        solver.add(c)
    result = solver.check()
    return result, solver.model() if result == z3.sat else div_tags

a = z3.Int('a')

# Lemma (a): all not divisible by a

case_a = prove_integrality_contradiction_z3([
    ('not_divides', 'a', 'x_1'),
    ('not_divides', 'a', 'x_2'),
    ('not_divides', 'a', 'x_3'),
], (a, a, a+1))
print("Lemma case (a):", case_a)

# Lemma (b): all divisible by a, none divisible by a²
case_b = prove_integrality_contradiction_z3([
    ('divides', 'a', 'x_1'),
    ('divides', 'a', 'x_2'),
    ('divides', 'a', 'x_3'),
    ('not_divides', 'a**2', 'x_1'),
    ('not_divides', 'a**2', 'x_2'),
    ('not_divides', 'a**2', 'x_3'),
], (a, a, a+1))
print("Lemma case (b):", case_b)
