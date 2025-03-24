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

    def set_constraint(self, function, ranges):
        self.constraint = Constraint(function, ranges)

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
        """Finds symbolic min and max satisfying divisibility conditions."""
        L = self.interval.start
        U = self.interval.end
        
        must_divide = [item[0] for item in self.get_divitems() if item[1] == True]
        must_not_divide = [item[0] for item in self.get_divitems() if item[1] == False]

        # Compute symbolic LCM of required divisors
        M = sp.lcm(must_divide)

        # Define k as a symbolic integer
        k = sp.symbols('k', integer=True)

        # Compute the first multiple of M greater than or equal to L (symbolically)
        min_elem_expr = sp.ceiling(L / M) * M

        # Ensure min_elem_expr is NOT divisible by elements in must_not_divide
        min_elem = sp.simplify(min_elem_expr)
        for n in must_not_divide:
            if sp.Mod(min_elem, n) == 0:
                min_elem += M

        # Compute the last multiple of M less than or equal to U (symbolically)
        max_elem_expr = sp.floor(U / M) * M
        
        # Ensure max_elem_expr is NOT divisible by elements in must_not_divide
        max_elem = sp.simplify(max_elem_expr)
        for n in must_not_divide:
            if sp.Mod(max_elem, n) == 0:
                max_elem -= M

        return sp.simplify(min_elem), sp.simplify(max_elem)

    def get_max(self):
        return self.max

    def get_min(self):
        return self.min

    def univariate_inequality_satisfies(self, inequality, var, condition):
        result = sp.solve_univariate_inequality(inequality, var, domain=sp.S.Integers)
        holds = sp.reduce_inequalities([inequality, condition])
        return holds, result

    def univariate_below_the_lower_bound(self, z):
        if len(self.symbols)==1:
            inequality = self.interval.start > z
            condition = self.symbols[0] >= 1
            holds, result = self.univariate_inequality_satisfies(inequality, self.symbols[0], condition)
            return holds
            
    def univariate_above_the_upper_bound(self, z):
        if len(self.symbols)==1:
            inequality = z > self.interval.end
            condition = self.symbols[0] >= 1
            holds, result = self.univariate_inequality_satisfies(inequality, self.symbols[0], condition)
            return holds

    def univariate_contains(self, z):
        L = self.interval.start
        U = self.interval.end

        # Collect divisibility conditions
        must_divide = [item[0] for item in self.get_divitems() if item[1] is True]
        must_not_divide = [item[0] for item in self.get_divitems() if item[1] is False]

        # Check if z is within the interval [L, U]
        in_range = sp.And(
            sp.Not(self.below_the_lower_bound(z)), 
            sp.Not(self.above_the_upper_bound(z))
        )

        # z must be divisible by all in must_divide
        div_conditions = [sp.Mod(z, d) == 0 for d in must_divide]

        # z must not be divisible by any in must_not_divide
        nondiv_conditions = [sp.Mod(z, n) != 0 for n in must_not_divide]

        # Combine all membership conditions
        membership_condition = sp.And(in_range, *div_conditions, *nondiv_conditions)

        # Only consider univariate membership condition — no substitution
        return sp.simplify(membership_condition)


