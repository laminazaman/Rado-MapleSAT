import sympy as sp
from formula_generator import FormulaGenerator
from polynomial_generator import PolynomialGenerator
from pysat.solvers import Solver

# Step 1: Define the symbolic variable 'a'
a = sp.symbols('a')


properties = {
    'upper_bound_polynomial': "a**3+5*a**2+7*a+1",
    'num_polynomials': 10,
    'max_degree': 3,
    'symbol': "a",
    'symbol_min': 26
}

g = PolynomialGenerator(properties)

g.generate_bounded_polynomials()
polynomials, solutions = g.generate_solutions()
print("Polynomials:")
print(polynomials)
print("Solutions (triples conaining polynomial indices)")
print(solutions)

fg = FormulaGenerator(polynomials, solutions, 3)
fg.generate_symbolic_formula()
f = fg.generate_numeric_formula()
print(f)

with Solver(use_timer = True) as s:
    for i in range(len(f)):
        s.add_clause(f[i])

    result = s.solve()

    print(s.get_model())