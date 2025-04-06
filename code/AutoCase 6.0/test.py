import z3 as z3
import sympy as sp
from z3_solver import Z3Solver

a, b, x, y, z = sp.symbols('a b x y z', integer=True, positive=True)

constraints = [
    sp.Mod(x, b) == 0,
    sp.Mod(y, b) == 0,
    sp.Mod(x, b**2) != 0,
    sp.Mod(y, b**2) != 0,
    #sp.Mod(z, b) == 0,
    sp.Eq(a * x + b * y, b * z)
]

    def no_integer_solution(self, lhs_vars, rhs_var):
        eq = sp.Eq(sum(self.equation[i] * lhs_vars[i] for i in range(len(lhs_vars))) + self.equation[-1] * rhs_var, 0)
        solver = Z3Solver(vars=lhs_vars + [rhs_var], constraints=[eq] + self.assumptions)
        return solver.check() != sp.sat

solver = Z3Solver([a,b,x,y,z], constraints)
print(solver.check())
