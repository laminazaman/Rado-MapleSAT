from divitems import DivItems
from divisibility import Divisibility
from constraint import Constraint
import sympy as sp

class Interval:
    def __init__(self, symbols, interval, divitems, constraint=None, constraints=None):
        self.interval = interval
        self.divitems = divitems
        self.symbols = symbols
        self.min, self.max = self.get_min_max()
        self.constraint = constraint
        self.constraints = constraints
        self.assumptions = None

    def set_constraint(self, function, ranges):
        self.constraint = Constraint(function, ranges)

    def set_assumptions(self, assumptions):
        self.assumptions = assumptions

    def get_interval(self):
        return [self.interval.start, self.interval.end]

    def get_divitems(self):
        return self.divitems.get()

    def get(self):
        return {
            'interval': self.get_interval(),
            'divitems': self.get_divitems(),
            'constraint': None if self.constraint == None else self.constraint.get(),
            'min': self.get_min(),
            'max': self.get_max() 
        }

    def get_min_max(self):
        L = self.interval.start
        U = self.interval.end

        must_divide = [item[0] for item in self.get_divitems() if item[1] == True]
        must_not_divide = [item[0] for item in self.get_divitems() if item[1] == False]

        M = sp.lcm(must_divide) if must_divide else 1

        min_elem = sp.ceiling(L / M) * M
        max_elem = sp.floor(U / M) * M

        for n in must_not_divide:
            if sp.Mod(min_elem, n) == 0:
                min_elem += M
            if sp.Mod(max_elem, n) == 0:
                max_elem -= M

        return sp.simplify(min_elem), sp.simplify(max_elem)

    def get_max(self):
        return self.max

    def get_min(self):
        return self.min

    def univariate_inequality_satisfies(self, inequality, var):
        result = sp.solve_univariate_inequality(inequality, var, domain=sp.S.Integers)
        holds = sp.reduce_inequalities([inequality, *self.assumptions])
        return holds, result

    def univariate_below_the_lower_bound(self, z):
        if len(self.symbols) == 1:
            inequality = self.interval.start > z
            holds, result = self.univariate_inequality_satisfies(inequality, self.symbols[0])
            return holds

    def univariate_above_the_upper_bound(self, z):
        if len(self.symbols) == 1:
            inequality = z > self.interval.end
            holds, result = self.univariate_inequality_satisfies(inequality, self.symbols[0])
            return holds

    def univariate_contains(self, z):
        L = self.interval.start
        U = self.interval.end

        must_divide = [item[0] for item in self.get_divitems() if item[1] is True]
        must_not_divide = [item[0] for item in self.get_divitems() if item[1] is False]

        in_range = sp.And(
            sp.Not(self.univariate_below_the_lower_bound(z)),
            sp.Not(self.univariate_above_the_upper_bound(z))
        )

        div_conditions = [sp.Mod(z, d) == 0 for d in must_divide]
        nondiv_conditions = [sp.Mod(z, n) != 0 for n in must_not_divide]

        membership_condition = sp.And(in_range, *div_conditions, *nondiv_conditions)
        return sp.simplify(membership_condition)

    # ------------------ Bivariate Support ------------------

    def bivariate_inequality_satisfies(self, inequality):
        try:
            simplified = sp.simplify(sp.And(inequality, *self.assumptions))
            if simplified is True:
                return True
            elif simplified is False:
                return False
            else:
                return sp.Implies(sp.And(*self.assumptions), inequality).simplify() is True
        except Exception:
            return None

    def bivariate_below_the_lower_bound(self, z):
        inequality = self.interval.start > z
        return self.bivariate_inequality_satisfies(inequality)

    def bivariate_above_the_upper_bound(self, z):
        inequality = z > self.interval.end
        return self.bivariate_inequality_satisfies(inequality)

    def bivariate_contains(self, z):
        L = self.interval.start
        U = self.interval.end

        must_divide = [item[0] for item in self.get_divitems() if item[1] is True]
        must_not_divide = [item[0] for item in self.get_divitems() if item[1] is False]

        below = self.bivariate_below_the_lower_bound(z)
        above = self.bivariate_above_the_upper_bound(z)

        if below is None or above is None:
            in_range = sp.And(sp.Not(sp.sympify(below)), sp.Not(sp.sympify(above)))
        else:
            in_range = not below and not above

        div_conditions = [sp.Mod(z, d) == 0 for d in must_divide]
        nondiv_conditions = [sp.Mod(z, n) != 0 for n in must_not_divide]

        return sp.simplify(sp.And(in_range, *div_conditions, *nondiv_conditions))

    def above_the_upper_bound(self, z):
        if len(self.symbols) == 1:
            return self.univariate_above_the_upper_bound(z)
        elif len(self.symbols) == 2:
            return self.bivariate_above_the_upper_bound(z)

    def below_the_lower_bound(self, z):
        if len(self.symbols) == 1:
            return self.univariate_below_the_lower_bound(z)
        elif len(self.symbols) == 2:
            return self.bivariate_below_the_lower_bound(z)

    def contains(self, z):
        if len(self.symbols) == 1:
            return self.univariate_contains(z)
        elif len(self.symbols) == 2:
            return self.bivariate_contains(z)
        