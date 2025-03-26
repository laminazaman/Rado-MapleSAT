import sympy as sp
from itertools import product

class FilteredInterval:
    def __init__(
        self, symbols, assumptions = [], bounds = [None, None],
        must_divide = [], must_not_divide = [], format_expr = None,
        constraints = []
    ):
        self.symbols = symbols
        self.assumptions = assumptions
        self.lower = bounds[0]
        self.upper = bounds[1]
        self.must_divide = must_divide
        self.must_not_divide = must_not_divide
        self.format_expr = format_expr
        self.format_vars = []
        self.format_ranges = {}
        self.constraints = constraints

    # ------------------------ Setup ------------------------

    def add_symbol(self, symbol):
        if symbol not in self.symbols:
            self.symbols.append(symbol)

    def set_assumptions(self, assumptions):
        self.assumptions = assumptions

    def get_symbols(self):
        return self.symbols

    def set_bounds(self, lower, upper):
        self.lower = sp.sympify(lower)
        self.upper = sp.sympify(upper)

    def get_bounds(self):
        return self.lower, self.upper

    def add_must_divide(self, d):
        self.must_divide.append(sp.sympify(d))

    def add_must_not_divide(self, d):
        self.must_not_divide.append(sp.sympify(d))

    def set_format_expression(self, expr, variables=[]):
        self.format_expr = sp.sympify(expr)
        self.format_vars = variables

    def set_format_ranges(self, ranges_dict):
        self.format_ranges = ranges_dict  # e.g. {i: (0, a), j: (1, b-1)}

    def add_constraint(self, condition):
        self.constraints.append(sp.sympify(condition))

    # ------------------------ Logic ------------------------

    def contains(self, z):
        in_bounds = sp.And(z >= self.lower, z <= self.upper)
        div_conditions = [sp.Mod(z, d) == 0 for d in self.must_divide]
        nondiv_conditions = [sp.Mod(z, n) != 0 for n in self.must_not_divide]
        constraint_conditions = sp.And(*self.constraints) if self.constraints else True

        if self.format_expr and self.format_vars and self.format_ranges:
            i_vals = {v: sp.Symbol(f"_check_{v}", integer=True) for v in self.format_vars}
            fz = self.format_expr.subs(i_vals)
            format_condition = sp.Eq(z, fz)

            range_conds = []
            for v in self.format_vars:
                lo, hi = self.format_ranges[v]
                range_conds.append(sp.And(i_vals[v] >= lo, i_vals[v] <= hi))
            format_full = sp.And(format_condition, *range_conds)
        else:
            format_full = True

        total_condition = sp.And(in_bounds, *div_conditions, *nondiv_conditions, constraint_conditions, format_full)
        return sp.simplify(sp.And(total_condition, *self.assumptions))

    def symbolic_size(self):
        if self.lower is None or self.upper is None:
            return None

        size_expr = self.upper - self.lower + 1
        base = sp.ceiling(self.lower)
        top = sp.floor(self.upper)

        if self.must_divide:
            lcm = sp.lcm(self.must_divide)
            count_div = sp.floor(top / lcm) - sp.ceiling(base / lcm) + 1
        else:
            count_div = top - base + 1

        count_excluded = 0
        for n in self.must_not_divide:
            count_excluded += sp.floor(top / n) - sp.ceiling(base / n) + 1

        return sp.simplify(count_div - count_excluded)



a = sp.Symbol('a', integer=True, positive=True)
i = sp.Symbol('i', integer=True)

B_1 = FilteredInterval(symbols=[a])
B_1.set_bounds(a**4 + a**2, a**4 + a**3 - a**2)
B_1.set_assumptions([a >= 2])
B_1.add_must_divide(a**2)

B_1.set_format_expression(i * a**2 + 1, variables=[i])
B_1.set_format_ranges({i: (1, a - 1)})

condition = B_1.contains(2 * a**2)

print(condition)
