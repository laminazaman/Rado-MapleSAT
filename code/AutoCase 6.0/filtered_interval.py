import sympy as sp
import z3 as z3
from z3_solver import Z3Solver

class FilteredInterval:
    def __init__(self, symbols, assumptions=[], bounds=[None, None], filters=[], excluded_intervals=[]):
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
        self.excluded_intervals = excluded_intervals

        # Concise lambda-style filters
        z = sp.Symbol('z', integer=True)
        for f in filters:
            try:
                self.add_constraint(f(z))
            except:
                raise ValueError("Invalid filter passed to FilteredInterval")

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

    def add_excluded_interval(self, interval):
        self.excluded_intervals.append(interval)

    def set_excluded_intervals(self, intervals):
        self.excluded_intervals = intervals

    # ------------------------ Check relations -------------------------
    def get_z3_constraints(self):
        import z3 as z3

        # Collect all symbolic names: main interval variables + format variables
        all_syms = set(self.symbols)
        if self.format_vars:
            all_syms.update(sp.Symbol(v) for v in self.format_vars)

        # Create Z3 integer variables for all symbolic names
        z3_vars = {str(sym): z3.Int(str(sym)) for sym in all_syms}
        constraints = []

        # Determine a primary symbol if available (used for bounds/div)
        primary = str(self.symbols[0]) if self.symbols else None
        z = z3_vars[primary] if primary is not None and primary in z3_vars else None

        def to_z3(expr):
            import sympy as sp
            from z3 import IntVal

            # If expr is already a number (SymPy or Python), return Z3 integer
            if isinstance(expr, (int, float)):
                return IntVal(int(expr))
            if isinstance(expr, sp.Integer):
                return IntVal(int(expr))
            if isinstance(expr, sp.Basic) and expr.is_number:
                return IntVal(int(expr.evalf()))
            
            # Otherwise evaluate using Z3 variable context
            return eval(str(expr), {}, z3_vars)

        # Bounds on the primary variable
        if z is not None and self.lower is not None:
            constraints.append(z >= to_z3(self.lower))
        if z is not None and self.upper is not None:
            constraints.append(z <= to_z3(self.upper))

        # Divisibility constraints
        if z is not None:
            for d in self.must_divide:
                d_z3 = to_z3(d)
                if not z3.is_int(d_z3) and not z3.is_int_value(d_z3):
                    raise TypeError(f"Expected Z3 integer divisor, got: {d} → {d_z3}")
                constraints.append(z % d_z3 == 0)

            for n in self.must_not_divide:
                n_z3 = to_z3(n)
                if not z3.is_int(n_z3) and not z3.is_int_value(n_z3):
                    raise TypeError(f"Expected Z3 integer divisor, got: {n} → {n_z3}")
                constraints.append(z % n_z3 != 0)

        # Format expression + ranges on format variables
        if self.format_expr and self.format_vars and self.format_ranges and z is not None:
            fmt_subs = {sp.Symbol(v): z3_vars[v] for v in self.format_vars}
            fmt_expr = self.format_expr.subs(fmt_subs)
            constraints.append(z == eval(str(fmt_expr), {}, z3_vars))
            for v in self.format_vars:
                lo, hi = self.format_ranges[v]
                constraints.append(z3_vars[v] >= int(lo))
                constraints.append(z3_vars[v] <= int(hi))

        # Symbolic assumptions and additional constraints
        for c in self.constraints + self.assumptions:
            constraints.append(eval(str(c), {}, z3_vars))

        return constraints, z3_vars


    # ------------------------ Violation Checks ------------------------
    ####################################################################
    def violates_integrality_(self, z_expr, input_intervals=None):
        z_expr = sp.together(z_expr)
        num = sp.simplify(sp.numer(z_expr))
        den = sp.simplify(sp.denom(z_expr))

        if den == 1:
            return False, None

        constraints = []
        z = sp.Symbol("z", integer=True)

        # Enforce integrality: num ≡ 0 mod den
        constraints.append(sp.Mod(num, den) == 0)
        constraints += self.assumptions

        # Optional: divisibility assumptions from inputs
        symbolic_explanation = ""
        if input_intervals:
            for interval in input_intervals:
                xi = interval['symbol']
                for div in interval.get('must_divide', []):
                    constraints.append(sp.Mod(xi, div) == 0)
                for div in interval.get('must_not_divide', []):
                    constraints.append(sp.Mod(xi, div) != 0)
                    # Special symbolic case: if den == b and xi not ≡ 0 mod b and gcd(a, b) = 1
                    if sp.gcd(num, div) == 1 and den == div:
                        symbolic_explanation = (
                            f"z = {sp.simplify(z_expr)} is not an integer because x is not divisible by {div} "
                            f"and gcd({num}, {div}) = 1 ⇒ denominator cannot cancel out."
                        )

        all_vars = list(z_expr.free_symbols)
        z3_vars = {str(s): z3.Int(str(s)) for s in all_vars}
        solver = Z3Solver(vars=z3_vars, constraints=constraints)

        if solver.check() != z3.sat:
            reason = symbolic_explanation or f"z = {sp.simplify(z_expr)} is not an integer under current assumptions"
            return True, reason
        else:
            return False, None


    def violates_integrality(z_expr, assumptions=[], input_intervals=None):
        z_expr = sp.together(z_expr)
        num = sp.simplify(sp.numer(z_expr))
        den = sp.simplify(sp.denom(z_expr))

        if den == 1:
            return False, None

        k = sp.Symbol("k", integer=True)
        integrality_eq = sp.Eq(num, den * k)

        constraints = [integrality_eq] + assumptions

        if input_intervals:
            for interval in input_intervals:
                xi = interval['symbol']
                for div in interval.get('must_divide', []):
                    constraints.append(sp.Mod(xi, div) == 0)
                for div in interval.get('must_not_divide', []):
                    constraints.append(sp.Ne(sp.Mod(xi, div), 0))

        vars = list(z_expr.free_symbols) + [k]
        solver = Z3Solver(vars=vars, constraints=constraints)
        
        if solver.check() == sp.sat:
            return False, None
        else:
            reason = f"z = {sp.simplify(z_expr)} is not an integer under current assumptions"
            return True, reason

    ####################################################################

    def violates_divisibility_constraint(self, z_expr, d, input_intervals, name):
        # Return True if z ≡ 0 mod d cannot be satisfied symbolically under given input assumptions.
        z_expr = sp.together(z_expr)
        num = sp.simplify(sp.numer(z_expr))
        den = sp.simplify(sp.denom(z_expr))
        combined_divisor = sp.simplify(d * den)

        # Collect assumptions from input intervals
        assumptions = []
        for interval in input_intervals:
            xi = interval['symbol']
            for div in interval.get('must_divide', []):
                assumptions.append(sp.Mod(xi, div) == 0)

        # Add divisibility constraint and interval's own assumptions
        div_constraint = sp.Mod(num, combined_divisor) == 0
        all_constraints = assumptions + [div_constraint] + self.assumptions

        symbols = list(set(z_expr.free_symbols).union(*(set([i['symbol']]) for i in input_intervals)))
        z3_vars = {str(s): z3.Int(str(s)) for s in symbols}

        solver = Z3Solver(vars=z3_vars, constraints=all_constraints)
        check = solver.check()
        if check != z3.sat:
            return True, f"z is not a multiple of {d} ⇒ z ∉ {name}"
        else:
            return False, None

    def violates_nondivisibility_constraint(self, z_expr, d, input_intervals, name):
        # Return True if z ≠ 0 mod d cannot be guaranteed symbolically under input assumptions.
        z_expr = sp.together(z_expr)
        num = sp.simplify(sp.numer(z_expr))
        den = sp.simplify(sp.denom(z_expr))
        combined_divisor = sp.simplify(d * den)

        assumptions = []
        for interval in input_intervals:
            xi = interval['symbol']
            for div in interval.get('must_divide', []):
                assumptions.append(sp.Eq(sp.Mod(xi, div), 0))

        # Try to guarantee that z is not divisible by d
        constraint = sp.Ne(sp.Mod(num, combined_divisor), 0)
        all_constraints = assumptions + [constraint] + self.assumptions

        symbols = list(set(z_expr.free_symbols).union(*(set([i['symbol']]) for i in input_intervals)))
        z3_vars = {str(s): z3.Int(str(s)) for s in symbols}

        solver = Z3Solver(vars=z3_vars, constraints=all_constraints)
        check = solver.check()
        if check != z3.sat:
            return True, f"z is a multiple of {d} ⇒ z ∉ {name}"
        else:
            return False, None
    ####################################################################

    ####################################################################
    def violates_lower(self, z, name):
        lhs = sp.together(z - self.lower)
        numerator = sp.simplify(sp.numer(lhs))
        denominator = sp.simplify(sp.denom(lhs))
        if denominator > 0:
            inequality = sp.StrictLessThan(numerator, 0)
        else:
            inequality = sp.StrictGreaterThan(numerator, 0)

        all_vars = list(set(self.symbols + [z]))
        constraints = list(self.assumptions)
        constraints.append(inequality)
        
        solver = Z3Solver(vars=all_vars, constraints=constraints)
        check = solver.check()
        if check == z3.unsat:
            return False, ""  
        else:
            return True, f"z <= {z} < {self.lower} = min({name})"

    def violates_upper(self, z, name):
        diff = sp.together(z - self.upper)
        numer = sp.simplify(sp.numer(diff))
        denom = sp.simplify(sp.denom(diff))
        if denom > 0:
            inequality = sp.StrictGreaterThan(numer, 0)  
        else:
            inequality = sp.StrictLessThan(numer, 0)

        all_vars = list(set(self.symbols + [z]))
        constraints = list(self.assumptions)
        constraints.append(inequality)

        solver = Z3Solver(vars=all_vars, constraints=constraints)
        check = solver.check()
        if check == z3.unsat:
            return False, ""  
        else:
            return True, f"z ≥ {z} > {self.upper} = max({name})"
    ####################################################################

    # ------------------------- Disjointness -----------------------------
    def is_disjoint(self, other):
        z = sp.Symbol('z', integer=True)
        all_vars = list(set(self.symbols + other.symbols + [z]))

        # Add format symbols from self and other
        fmt_syms_self = {v: sp.Symbol(f"_fmt_{str(v)}", integer=True) for v in self.format_vars}
        fmt_syms_other = {v: sp.Symbol(f"_fmt_{str(v)}", integer=True) for v in other.format_vars}
        all_vars.extend(fmt_syms_self.values())
        all_vars.extend(fmt_syms_other.values())

        # Substitute map for constraints
        fmt_subs_self = {v if isinstance(v, sp.Symbol) else sp.Symbol(v): fmt_syms_self[v] for v in self.format_vars}
        fmt_subs_other = {v if isinstance(v, sp.Symbol) else sp.Symbol(v): fmt_syms_other[v] for v in other.format_vars}

        # Start constraints
        constraints = list(self.assumptions + other.assumptions)
        if self.lower is not None:
            constraints.append(z >= self.lower)
        if self.upper is not None:
            constraints.append(z <= self.upper)

        if other.lower is not None:
            constraints.append(z >= other.lower)
        if other.upper is not None:
            constraints.append(z <= other.upper)

        # Divisibility constraints
        for d in self.must_divide:
            constraints.append(sp.Mod(z, d) == 0)
        for n in self.must_not_divide:
            constraints.append(sp.Mod(z, n) != 0)
        for d in other.must_divide:
            constraints.append(sp.Mod(z, d) == 0)
        for n in other.must_not_divide:
            constraints.append(sp.Mod(z, n) != 0)

        # Format expressions and ranges from self
        if self.format_expr and self.format_vars and self.format_ranges:
            fz_self = self.format_expr.subs(fmt_subs_self)
            constraints.append(sp.Eq(z, fz_self))
            for v, (lo, hi) in self.format_ranges.items():
                vi = fmt_syms_self[v]
                lo = sp.sympify(lo).subs(fmt_subs_self)
                hi = sp.sympify(hi).subs(fmt_subs_self)
                if hasattr(lo, 'has') and lo.has(sp.floor):
                    lo = lo.replace(sp.floor, lambda x: x)
                if hasattr(hi, 'has') and hi.has(sp.floor):
                    hi = hi.replace(sp.floor, lambda x: x)
                constraints.append(vi >= lo)
                constraints.append(vi <= hi)

        # Format expressions and ranges from other
        if other.format_expr and other.format_vars and other.format_ranges:
            fz_other = other.format_expr.subs(fmt_subs_other)
            constraints.append(sp.Eq(z, fz_other))
            for v, (lo, hi) in other.format_ranges.items():
                vi = fmt_syms_other[v]
                lo = sp.sympify(lo).subs(fmt_subs_other)
                hi = sp.sympify(hi).subs(fmt_subs_other)
                if hasattr(lo, 'has') and lo.has(sp.floor):
                    lo = lo.replace(sp.floor, lambda x: x)
                if hasattr(hi, 'has') and hi.has(sp.floor):
                    hi = hi.replace(sp.floor, lambda x: x)
                constraints.append(vi >= lo)
                constraints.append(vi <= hi)

        # Apply substitutions to all constraints
        constraints = [
            c.subs(fmt_subs_self).subs(fmt_subs_other) if isinstance(c, sp.Basic) else c
            for c in constraints
        ]

        solver = Z3Solver(vars=all_vars, constraints=constraints)
        return solver.model() is None

    # ------------------------- Symbolic Size ----------------------------
    def symbolic_size(self):
        base_size = None

        if self.format_expr and self.format_vars and self.format_ranges:
            # ------------------ Format-based Interval ------------------
            index_order = list(self.format_vars)
            index_ranges = self.format_ranges

            def build_nested_sum(depth=0):
                if depth == len(index_order):
                    return 1  # Base case: product of counts

                var = index_order[depth]
                lo, hi = index_ranges[var]
                lo = sp.sympify(lo)
                hi = sp.sympify(hi)

                # Simplify floor if present
                if hasattr(lo, 'has') and lo.has(sp.floor):
                    lo = lo.replace(sp.floor, lambda x: x)
                if hasattr(hi, 'has') and hi.has(sp.floor):
                    hi = hi.replace(sp.floor, lambda x: x)

                return sp.Sum(build_nested_sum(depth + 1), (var, lo, hi))

            sum_expr = build_nested_sum()
            try:
                base_size = sp.simplify(sum_expr.doit())
            except Exception:
                base_size = sum_expr

        else:
            # ------------------ Regular Interval Case ------------------
            if self.lower is None or self.upper is None:
                return None

            base = sp.ceiling(self.lower)
            top = sp.floor(self.upper)
            total_count = top - base + 1

            if len(self.must_divide) > 0:
                lcm = sp.lcm(self.must_divide)
                count_div = sp.floor(top / lcm) - sp.floor((base - 1) / lcm)
            else:
                count_div = total_count

            count_excluded = 0
            for n in self.must_not_divide:
                count_excluded += sp.floor(top / n) - sp.floor((base - 1) / n)

            base_size = sp.simplify(count_div - count_excluded)

        # ------------------ Subtract Excluded Intervals ------------------
        #print(base_size)
        if hasattr(self, 'excluded_intervals'):
            for excl in self.excluded_intervals:
                excl_size = excl.symbolic_size()
                #print(excl_size)
                if excl_size is not None:
                    base_size -= excl_size

        return sp.simplify(base_size)




