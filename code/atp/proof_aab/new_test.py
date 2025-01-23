from sympy import symbols, Eq, simplify, denom, solve, linsolve, diophantine, isprime, div

# Define symbolic variables
a = symbols('a', positive=True, integer=True)
m_1 = symbols('m_1', positive=True, integer=True)
m_2 = symbols('m_2', positive=True, integer=True)
m_3 = symbols('m_3', positive=True, integer=True)
r_1 = symbols('r_1', positive=True, integer=True)
r_2 = symbols('r_2', positive=True, integer=True)
r_3 = symbols('r_3', positive=True, integer=True)
k_1 = symbols('k_1', positive=True, integer=True)
k_2 = symbols('k_2', positive=True, integer=True)
k_3 = symbols('k_3', positive=True, integer=True)

cases = [
    {
        'x': m_1*a*(a+1)+r_1,
        'y': m_2*a*(a+1)+r_2,
        'z': k_3 * a**2,
        'solve_for': k_3
    },
    {
        'x': m_1*a*(a+1)+r_1,
        'z': m_3*a*(a+1)+r_3,
        'y': k_2 * a**2,
        'solve_for': k_2
    },
    {
        'y': m_2*a*(a+1)+r_2,
        'z': m_3*a*(a+1)+r_3,
        'x': k_1 * a**2,
        'solve_for': k_1
    },
    {
        'x': m_1*a*(a+1)+r_1,
        'y': k_2 * a**2,
        'z': k_3 * a**2,
        'solve_for': k_3
    },
    {
        'x': k_1 * a**2,
        'y': k_2 * a**2,
        'z': m_3 * a * (a+1) + r_3,
        'solve_for': k_1+k_2
    },
    {
        'x': k_1 * a**2,
        'y': m_2 * a * (a+1) + r_2,
        'z': k_3 * a**2,
        'solve_for': k_3
    }
]

for i in range(len(cases)):
    case = cases[i]
    e = Eq(a * case['x'] + a * case['y'], (a+1) * case['z'])
    r = solve(simplify(e), case['solve_for'])
    print(r)
    s = simplify(r[0])

    n, d = s.as_numer_denom()
    q, r = div(n, d)

    print(n,d)
    print(f"x: {case['x']}")
    print(f"y: {case['y']}")
    print(f"z: {case['z']}")
    print(f"solve for: {case['solve_for']}")
    print(f"Divisor: {d}")
    print(f"Quotient: {q}")
    print(f"Remainder: {r}")
