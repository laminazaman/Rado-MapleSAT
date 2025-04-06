import sympy as sp
from itertools import product
from filtered_interval import FilteredInterval
from z3_solver import Z3Solver
import z3 as z3
import pprint


class FilteredIntervalsColorCaseProver:
    def __init__(self):
        self.intervals = dict()
        self.colouring = dict()
        self.equation = list()
        self.statement = ""
        self.assumptions = []

    def set_statement(self, statement):
        self.statement = statement

    def set_equation(self, eq):
        self.equation = eq

    def set_assumptions(self, assumptions):
        self.assumptions = assumptions

    def add_interval(self, name, interval: FilteredInterval):
        interval.set_assumptions(self.assumptions)
        self.intervals[name] = interval

    def add_interval_to_colour(self, c, name):
        if c not in self.colouring:
            self.colouring[c] = []
        self.colouring[c].append(name)

    def add_intervals_to_colour(self, c, names):
        for name in names:
            self.add_interval_to_colour(c, name)

    def generate_variable_containments(self, m, t):
        return list(product(range(t), repeat=m-1))

    def is_feasible(self, col, containment):
        # Assume all are feasible (can override for smart constraints)
        return True

    def generate_colour_cases(self, col):
        m = len(self.equation)
        t = len(self.colouring[col])
        containments = self.generate_variable_containments(m, t)
        cases = []
        for c in containments:
            if not self.is_feasible(col, c):
                continue
            lhs_intervals = [self.colouring[col][c[i]] for i in range(m - 1)]
            earliest_interval = sorted(lhs_intervals)[0]
            z_intervals = [name for name in self.colouring[col] if name >= earliest_interval]
            cases.append([tuple(lhs_intervals), z_intervals])
        return cases

    def generate_cases(self, n):
        if not self.covers_the_overall_interval(n):
            print("Partition does not seem to be correct!")
            exit(0)
        else:
            print("Partition is correct!")
        
        return {c: self.generate_colour_cases(c) for c in self.colouring}

    def get_z_expr(self, var_names=None):
        import sympy as sp
        n = len(self.equation)
        if var_names is None:
            var_names = [f'x{i+1}' for i in range(n)]
        vars = sp.symbols(var_names)
        lhs = sum(self.equation[i] * vars[i] for i in range(n - 1))
        z = vars[-1]
        return sp.solve(lhs - self.equation[-1] * z, z)[0]

    def generate_proof(self, colour_cases):
        output = {}
        output_verified = True
        z = sp.Symbol('z', integer=True)

        for colour_case, cases in colour_cases.items():
            output[colour_case] = []

            for case_index, case in enumerate(cases):
                print(f"Case {case_index + 1} — LHS intervals: {case[0]}, RHS interval candidates: {case[1]}")
                lhs_intervals = case[0]
                rhs_interval_names = case[1]

                lhs_vars = [sp.Symbol(f"x_{i+1}", integer=True, positive=True) for i in range(len(lhs_intervals))]
                rhs_var = sp.Symbol(f"x_{len(lhs_intervals)+1}", integer=True, positive=True)

                lhs_bounds = [self.intervals[name].get_bounds() for name in lhs_intervals]
                lhs_min = sum(self.equation[i] * lhs_bounds[i][0] for i in range(len(lhs_bounds)))
                lhs_max = sum(self.equation[i] * lhs_bounds[i][1] for i in range(len(lhs_bounds)))

                rhs_coeff = self.equation[-1]
                z_min = sp.simplify(lhs_min / rhs_coeff)
                z_max = sp.simplify(lhs_max / rhs_coeff)

                # Check gcd-based contradictions before Z3
                if len(lhs_vars) >= 1:
                    a = self.equation[0]
                    b = self.equation[1]
                    if sp.gcd(a, b) == 1:
                        x1_interval = self.intervals[lhs_intervals[0]]
                        if b in x1_interval.must_not_divide:
                            print(f"Because x₁ ∈ {lhs_intervals[0]}, and x₁ is not divisible by {b}, but a = {a} and gcd({a}, {b}) = 1 ⇒ x₁ ≡ 0 mod {b} is required ⇒ contradiction for all RHS intervals")
                            print()
                            continue

                equation_unsat = self.no_integer_solution(lhs_vars, rhs_var, lhs_intervals, case[1], True)
                solution_exists = not equation_unsat
                if solution_exists:
                    output_verified = False
                
        #print(f"{self.statement}\n")
        #pprint.pprint(output)
        print(f"\nAll cases led to contradiction?: {output_verified}")

    def cross_multiply_constraint(self, expr):
        """If expr is of the form lhs < rhs with division, multiply both sides by denominator."""
        if isinstance(expr, sp.Rel):
            lhs = sp.together(expr.lhs)
            rhs = sp.together(expr.rhs)

            lhs_num, lhs_den = sp.fraction(lhs)
            rhs_num, rhs_den = sp.fraction(rhs)

            lhs_expr = lhs_num * rhs_den
            rhs_expr = rhs_num * lhs_den

            return expr.func(lhs_expr, rhs_expr)

        return expr

    def no_integer_solution(self, lhs_vars, rhs_var, lhs_intervals, rhs_candidates, explain=False):
        substitutions = {}
        extra_constraints = []
        new_vars = list(lhs_vars)
        explanations = []

        for i, var in enumerate(lhs_vars):
            interval = self.intervals[lhs_intervals[i]]
            if interval.format_expr and interval.format_vars and interval.format_ranges:
                fmt_syms = {}
                for v in interval.format_vars:
                    fmt_syms[v] = sp.Symbol(f"{v}_{i}", integer=True)
                    new_vars.append(fmt_syms[v])
                substitutions[var] = interval.format_expr.subs(fmt_syms)
                for v in interval.format_vars:
                    lo, hi = interval.format_ranges[v]
                    lo = sp.sympify(lo)
                    hi = sp.sympify(hi)
                    if hasattr(lo, 'has') and lo.has(sp.floor):
                        lo = lo.replace(sp.floor, lambda x: sp.simplify(x))
                    if hasattr(hi, 'has') and hi.has(sp.floor):
                        hi = hi.replace(sp.floor, lambda x: x)
                    constraints = [fmt_syms[v] >= lo, fmt_syms[v] <= hi]
                    extra_constraints.extend(constraints)
                    if explain:
                        explanations.append((f"format_range: {v}_{i} in [{lo}, {hi}]", constraints))
            if True:
                lo, hi = interval.get_bounds()
                lower = var >= lo
                upper = var <= hi
                extra_constraints.extend([lower, upper])

                for d in interval.must_divide:
                    c = sp.Mod(var, d) == 0
                    extra_constraints.append(c)
                    if explain:
                        explanations.append((f"{var} divisible by {d}", [c]))
                for d in interval.must_not_divide:
                    c = sp.Mod(var, d) != 0
                    extra_constraints.append(c)
                    if explain:
                        explanations.append((f"{var} not divisible by {d}", [c]))

        eq_expr = sum(self.equation[i] * substitutions.get(lhs_vars[i], lhs_vars[i]) for i in range(len(lhs_vars))) + self.equation[-1] * rhs_var
        eq = sp.Eq(eq_expr, 0)

        constraints = [eq] + self.assumptions + extra_constraints
        solver = Z3Solver(vars=new_vars + [rhs_var], constraints=constraints)
        result = solver.check()

        if not explain:
            return result != z3.sat

        # Compute symbolic lhs_min and lhs_max for explanation
        lhs_min_expr = sum(self.equation[i] * (self.intervals[lhs_intervals[i]].get_bounds()[0]) for i in range(len(lhs_vars)))
        lhs_max_expr = sum(self.equation[i] * (self.intervals[lhs_intervals[i]].get_bounds()[1]) for i in range(len(lhs_vars)))
        rhs_coeff = self.equation[-1]
        z_min_expr = sp.simplify(lhs_min_expr / rhs_coeff)
        z_max_expr = sp.simplify(lhs_max_expr / rhs_coeff)

        # If UNSAT, check which individual component caused it
        if result != z3.sat:
            print("No Integer solution exists. Diagnosing causes...")
            print(f"z_min = {z_min_expr}, z_max = {z_max_expr}")
            print("Symbolic contradiction summary:")
            #for name, interval in self.intervals.items():
            for name in rhs_candidates:
                lo, hi = self.intervals[name].get_bounds()
                #print(f"LO: {lo}   HI: {hi}")
                check = Z3Solver(vars=[rhs_var], constraints=[self.cross_multiply_constraint(z_min_expr > hi)] + self.assumptions)
                if check.check() == z3.sat:
                    print(f"{rhs_var} >= {z_min_expr} > {hi} = max({name}) ⇒ z ∉ {name}")
                check = Z3Solver(vars=[rhs_var], constraints=[self.cross_multiply_constraint(z_max_expr < lo)] + self.assumptions)
                if check.check() == z3.sat:
                    print(f"{rhs_var} <= {z_max_expr} < {lo} = min({name}) ⇒ z ∉ {name}")
            for label, group in explanations:
                for i, single in enumerate(group):
                    test_constraints = [eq] + self.assumptions + [single]
                    s = Z3Solver(vars=new_vars + [rhs_var], constraints=test_constraints)
                    if s.check() != z3.sat:
                        natural_expl = ""
                        if "divisible by" in label:
                            natural_expl = f"{label} forces {var} ≡ 0 mod {d}, which violates {lhs_intervals[i]} assumptions"
                        elif "not divisible by" in label:
                            natural_expl = f"{label} requires {var} ≢ 0 mod {d}, conflicting with {lhs_intervals[i]}"
                        elif "lower bound" in label:
                            natural_expl = f"{var} ≥ {lo}"
                        elif "upper bound" in label:
                            natural_expl = f"{var} ≤ {hi}"
                        else:
                            natural_expl = f"Constraint {single} is incompatible with equation"
                        #print(f"Constraint on {var} from interval {lhs_intervals[i]}: {label} → {natural_expl} ⇒ z ∉ {name}")
                        print(f"{natural_expl} ⇒ z ∉ {name}")

            print()

        return result != z3.sat

    def symbolic_difference_less_than_one(self, expr1, expr2, variables):
        from z3_solver import Z3Solver
        diff = sp.simplify(expr1 - expr2)
        constraint = sp.StrictLessThan(diff, 1)
        solver = Z3Solver(vars=variables, constraints=[constraint])
        return solver.check(), solver.model()

    def covers_the_overall_interval(self, n):
        # Check symbolic disjointness
        disjoint = True
        names = list(self.intervals.keys())
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                iv1 = self.intervals[names[i]]
                iv2 = self.intervals[names[j]]
                if not iv1.is_disjoint(iv2):
                    disjoint = False
                    print(f"{names[i]} and {names[j]} are not disjoint.")

        sizes = []
        for name in self.intervals:
            expr = sp.simplify(self.intervals[name].symbolic_size())
            expr = expr.replace(sp.floor, lambda x: sp.simplify(x))
            expr = sp.simplify(expr, rational=True)
            expr = sp.together(expr)

            sizes.append(expr)
        total_size = sp.simplify(sum(sizes))
        a = sp.Symbol('a', integer=True)
        check, model = self.symbolic_difference_less_than_one(total_size, n, list(n.free_symbols))
        matches = check 
        if not matches:
            print(f"Total symbolic size = {total_size}, expected = {n}")
            for name in self.intervals:
                expr = self.intervals[name].symbolic_size()
                expr = expr.replace(sp.floor, lambda x: sp.simplify(x))
                expr = sp.simplify(expr, rational=True)
                print(f"{name} size = {expr}")

        return matches and disjoint
