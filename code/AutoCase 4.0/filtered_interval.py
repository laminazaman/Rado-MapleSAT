import sympy as sp

class FilteredInterval:
    def __init__(
        self, symbols, assumptions=[], bounds=[None, None]
    ):
        self.symbols = symbols
        self.assumptions = assumptions
        self.lower = bounds[0]
        self.upper = bounds[1]
        self.must_divide = []
        self.must_not_divide = []
        self.format_expr = None
        self.format_vars = []
        self.format_ranges = {}
        self.constraints = []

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
        self.format_ranges = ranges_dict

    def add_constraint(self, condition):
        self.constraints.append(sp.sympify(condition))

    # ------------------------ Violation Checks ------------------------

    def violates_integrality(self, z):
        with sp.assuming(*self.assumptions):
            is_int = sp.ask(sp.Q.integer(z))
        if is_int is False:
            return True, f"z = {z} is not an integer"
        elif is_int is None:
            return True, f"Cannot determine whether z = {z} is integral"
        return False, ""

    def inequality_true_under_assumptions(self, inequality, assumptions, symbols):
        for sym in symbols:
            try:
                domains = [sp.solveset(cond, sym, domain=sp.S.Reals) for cond in assumptions]
                assumption_domain = sp.Intersection(*domains)

                inequality_domain = sp.solveset(inequality, sym, domain=sp.S.Reals)
                if assumption_domain.is_subset(inequality_domain):
                    return True
            except Exception:
                continue
        return None  # Undecidable


    def violates_lower(self, z):
        expr = sp.simplify(self.lower - z)  
        inequality = expr > 0 

        # First attempt: use sympy.ask directly with assumptions
        try:
            result = sp.ask(inequality, self.assumptions)
            if result is True:
                return True, f"z ≤ {z} < {self.lower}"
            elif result is False:
                return False, ""
        except:
            pass

        # Second attempt: reduce inequalities under assumptions
        try:
            # Try reduce_inequalities directly under assumptions
            result = sp.reduce_inequalities([inequality, *self.assumptions])
            if result is True:
                return True, f"z ≤ {z} < {self.lower}"
            elif result is False:
                return False, ""
        except:
            pass

        # Third attempt: solve inequality symbolically and compare domains
        result = self.inequality_true_under_assumptions(inequality, self.assumptions, self.symbols)
        if result:
            return True, f"(solve) z ≤ {z} < {self.lower}"

        return False, ""


    def violates_upper(self, z):
        expr = sp.simplify(z - self.upper)
        inequality = expr > 0  # Equivalent to: z > upper

        # First attempt: use sympy.ask directly with assumptions
        try:
            result = sp.ask(inequality, self.assumptions)
            if result is True:
                return True, f"z ≥ {z} > {self.upper}"
            elif result is False:
                return False, ""
        except:
            pass

        # Second attempt: reduce inequalities under assumptions
        try:
            result = sp.reduce_inequalities([inequality, *self.assumptions])
            if result is True:
                return True, f"z ≥ {z} > {self.upper}"
            elif result is False:
                return False, ""
        except:
            pass

        # Third attempt: solve inequality symbolically and compare domains
        result = self.inequality_true_under_assumptions(inequality, self.assumptions, self.symbols)
        if result:
            return True, f"(solve) z ≥ {z} > {self.upper}"

        return False, ""

    def violates_must_divide(self, z):
        for d in self.must_divide:
            with sp.assuming(*self.assumptions):
                if sp.ask(sp.Mod(z, d) != 0):
                    return True, f"z = {z} is not divisible by {d}"
        return False, ""

    def violates_must_not_divide(self, z):
        for n in self.must_not_divide:
            with sp.assuming(*self.assumptions):
                if sp.ask(sp.Mod(z, n) == 0):
                    return True, f"z = {z} is divisible by forbidden {n}"
        return False, ""

    def violates_constraints(self, z):
        for c in self.constraints:
            with sp.assuming(*self.assumptions):
                if not sp.ask(c.subs('z', z)):
                    return True, f"z = {z} fails constraint {c}"
        return False, ""

    def violates_format(self, z):
        if not (self.format_expr and self.format_vars and self.format_ranges):
            return False, ""

        i_syms = {v: sp.Symbol(f"_check_{v}", integer=True) for v in self.format_vars}
        fz = self.format_expr.subs(i_syms)
        match = sp.Eq(z, fz)

        ranges = []
        for v in self.format_vars:
            lo, hi = self.format_ranges[v]
            ranges.append(sp.And(i_syms[v] >= lo, i_syms[v] <= hi))

        format_condition = sp.And(match, *ranges)

        with sp.assuming(*self.assumptions):
            if sp.ask(format_condition) is not True:
                return True, f"z = {z} doesn't match format {self.format_expr} with vars {self.format_vars}"

        return False, ""

    # ------------------------- Disjointness -----------------------------
    def is_disjoint(self, other):
        z = sp.Symbol('z', integer=True)

        # Combine logical assumptions from both intervals
        combined_assumptions = list(set(self.assumptions + other.assumptions))
        condition_self = self.contains(z)
        condition_other = other.contains(z)

        print(condition_self)
        print(condition_other)

        overlap_condition = sp.And(condition_self, condition_other)

        with sp.assuming(*combined_assumptions):
            result = sp.satisfiable(overlap_condition, algorithm='dpll2')
            print(result)
        return result is False  # If unsatisfiable ⇒ intervals are disjoint
    


    # ------------------------ Combined Condition ------------------------

    def contains(self, z):
        conditions = [
            not self.violates_lower(z)[0],
            not self.violates_upper(z)[0],
            not self.violates_must_divide(z)[0],
            not self.violates_must_not_divide(z)[0],
            not self.violates_constraints(z)[0],
            not self.violates_format(z)[0],
        ]
        return all(conditions)

    def symbolic_size(self):
        if self.lower is None or self.upper is None:
            return None

        base = sp.ceiling(self.lower)
        top = sp.floor(self.upper)

        total_count = top - base + 1
        
        if len(self.must_divide)>0:
            lcm = sp.lcm(self.must_divide)
            count_div = sp.floor(top / lcm) - sp.floor((base - 1) / lcm)
        else:
            count_div = total_count

        count_excluded = 0
        for n in self.must_not_divide:
            count_excluded += sp.floor(top / n) - sp.floor((base - 1) / n)

        # Return simplified size
        return sp.simplify(count_div - count_excluded)
