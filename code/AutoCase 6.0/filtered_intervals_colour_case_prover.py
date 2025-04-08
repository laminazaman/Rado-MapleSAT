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
        case_number = 0
        for colour_case, cases in colour_cases.items():
            output[colour_case] = []

            for case in cases:
                print(f"Case {case_number + 1} — LHS intervals: {case[0]}, RHS interval candidates: {case[1]}")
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
                
                
                # Generalized gcd-based contradiction detection
                gcd_contradiction = False
                for i in range(len(lhs_vars)):
                    xi = lhs_vars[i]
                    ci = self.equation[i]
                    xi_interval = self.intervals[lhs_intervals[i]]
                    for j in range(len(lhs_vars)):
                        if i == j:
                            continue
                        cj = self.equation[j]
                        if sp.gcd(ci, cj) == 1:
                            if cj in xi_interval.must_not_divide:
                                print(f"Because {xi} ∈ {lhs_intervals[i]}, and {xi} is not divisible by {cj},")
                                print(f"but coeffs: {ci} and {cj} satisfy gcd({ci}, {cj}) = 1 ⇒ {xi} ≡ 0 mod {cj} is required")
                                print(f"⇒ contradiction for all RHS intervals\n")
                                gcd_contradiction = True
                                break
                    if gcd_contradiction:
                        break
                                
                bound_contradiction = False
                for target in rhs_interval_names:
                    interval = self.intervals[target]
                    lo, hi = interval.get_bounds()
                    """
                    z_min_cmp = self.cross_multiply_constraint(sp.StrictGreaterThan(z_min, hi))
                    z_max_cmp = self.cross_multiply_constraint(sp.StrictLessThan(z_max, lo))
         
                    if Z3Solver(vars=[rhs_var], constraints=[sp.expand(z_min_cmp)] + self.assumptions).check() == z3.sat:
                        print(f"{rhs_var} ≥ {z_min} > {hi} = max({target}) ⇒ z ∉ {target}")
                        bound_contradiction = True
                    elif Z3Solver(vars=[rhs_var], constraints=[sp.expand(z_max_cmp)] + self.assumptions).check() == z3.sat:
                        print(f"{rhs_var} ≤ {z_max} < {lo} = min({target}) ⇒ z ∉ {target}")
                        bound_contradiction = True                    
                    """
                    z_min_cmp = sp.StrictGreaterThan(z_min, hi)
                    z_max_cmp = sp.StrictLessThan(z_max, lo)
                    
                    constraints = [z_min_cmp] + self.assumptions
                    vars = Z3Solver.extract_all_symbols(constraints)
                    if Z3Solver(vars=vars, constraints=constraints).check() == z3.sat:
                        print(f"{rhs_var} ≥ {z_min} > {hi} = max({target}) ⇒ z ∉ {target}")
                        bound_contradiction = True

                    constraints = [z_max_cmp] + self.assumptions
                    vars = Z3Solver.extract_all_symbols(constraints)
                    if Z3Solver(vars=vars, constraints=constraints).check() == z3.sat:
                        print(f"{rhs_var} ≤ {z_max} < {lo} = min({target}) ⇒ z ∉ {target}")
                        bound_contradiction = True
                    
                    equation_unsat = self.no_integer_solution(lhs_vars, rhs_var, lhs_intervals, rhs_interval_names, target, True)
                    solution_exists = not equation_unsat and not bound_contradiction and not gcd_contradiction
                    if solution_exists:
                        output_verified = False
                    case_number += 1
                print()
        print(f"\nAll cases led to contradiction?: {output_verified}")

    def cross_multiply_constraint(self, expr):
        if isinstance(expr, sp.Rel):
            lhs = sp.together(expr.lhs)
            rhs = sp.together(expr.rhs)

            lhs_num, lhs_den = sp.fraction(lhs)
            rhs_num, rhs_den = sp.fraction(rhs)

            lhs_expr = lhs_num * rhs_den
            rhs_expr = rhs_num * lhs_den
            return expr.func(lhs_expr, rhs_expr)

        return expr

    def no_integer_solution(self, lhs_vars, rhs_var, lhs_intervals, rhs_candidates, target, explain=False):
        substitutions = {}
        constraints = []
        new_vars = list(lhs_vars)
        explanations = []

        for i, var in enumerate(lhs_vars):
            interval = self.intervals[lhs_intervals[i]]
            if interval.format_expr and interval.format_vars and interval.format_ranges:
                fmt_syms = {v: sp.Symbol(f"{v}_{i}", integer=True) for v in interval.format_vars}
                new_vars.extend(fmt_syms.values())
                substitutions[var] = interval.format_expr.subs(fmt_syms)
                for v in interval.format_vars:
                    lo, hi = map(sp.sympify, interval.format_ranges[v])
                    lo, hi = map(lambda x: x.replace(sp.floor, lambda y: sp.simplify(y)) if hasattr(x, 'has') and x.has(sp.floor) else x, (lo, hi))
                    constraints += [fmt_syms[v] >= lo, fmt_syms[v] <= hi]
                    if explain:
                        explanations.append((f"format_range: {v}_{i} in [{lo}, {hi}]", [fmt_syms[v] >= lo, fmt_syms[v] <= hi]))
            else:
                substitutions[var] = var

            lo, hi = interval.get_bounds()
            constraints += [var >= lo, var <= hi]
            for d in interval.must_divide:
                c = sp.Mod(var, d) == 0
                constraints.append(c)
                if explain:
                    explanations.append((f"{var} divisible by {d}", [c]))
            for d in interval.must_not_divide:
                c = sp.Mod(var, d) != 0
                constraints.append(c)
                if explain:
                    explanations.append((f"{var} not divisible by {d}", [c]))

        eq_expr = sum(self.equation[i] * substitutions[lhs_vars[i]] for i in range(len(lhs_vars))) - self.equation[-1] * rhs_var
        eq = sp.Eq(eq_expr, 0)
        all_constraints = [eq] + self.assumptions + constraints

        solver = Z3Solver(vars=new_vars + [rhs_var], constraints=all_constraints)
        result = solver.check()

        if not explain:
            return result != z3.sat

        if result != z3.sat:
            print("No Integer solution exists. Diagnosing causes...")
            print("Symbolic contradiction summary:")
            
            for label, group in explanations:
                for single in group:
                    partial_solver = Z3Solver(vars=new_vars + [rhs_var], constraints=[eq] + self.assumptions + [single])
                    if partial_solver.check() != z3.sat:
                        print(f"{label} ⇒ z ∉ {target}")
                        break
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
