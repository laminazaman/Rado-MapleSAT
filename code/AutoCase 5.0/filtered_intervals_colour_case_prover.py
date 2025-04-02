import sympy as sp
from itertools import product
from filtered_interval import FilteredInterval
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
        return sp.solve(lhs + self.equation[-1] * z, z)[0]

    def generate_proof(self, colour_cases):
        output = {}
        output_verified = True
        z = sp.Symbol('z', integer=True)

        for colour_case, cases in colour_cases.items():
            output[colour_case] = []

            for case in cases:
                lhs_intervals = case[0]
                z_min = sp.simplify(sum(
                    self.intervals[name].get_bounds()[0] * self.equation[i]
                    for i, name in enumerate(lhs_intervals)
                ) / self.equation[-1])

                z_max = sp.simplify(sum(
                    self.intervals[name].get_bounds()[1] * self.equation[i]
                    for i, name in enumerate(lhs_intervals)
                ) / self.equation[-1])

                subcase = {
                    f"x_{i+1}": {
                        'in': name,
                        'range': self.intervals[name].get_bounds(),
                        'divisible_by': [str(d) for d in self.intervals[name].must_divide],
                        'not_divisible_by': [str(d) for d in self.intervals[name].must_not_divide],
                    } for i, name in enumerate(lhs_intervals)
                }

                subcase[f"x_{len(lhs_intervals)+1}"] = {
                    '>=': z_min,
                    '<=': z_max,
                    'in': {},
                }

                subcase['a'] = []
                for case2 in case[1]:
                    interval = self.intervals[case2]

                    violates_lower, lmsg = interval.violates_lower(z_max)
                    if violates_lower:
                        subcase['a'].append(f"{lmsg} ⇒ z ∉ {case2}")

                    violates_upper, umsg = interval.violates_upper(z_min)
                    if violates_upper:
                        subcase['a'].append(f"{umsg} ⇒ z ∉ {case2}")
                    
                    z_expr = self.get_z_expr()
                    violates_integrality, msg = interval.violates_integrality(z_expr)
                    if violates_integrality:
                        subcase['a'].append(f"{msg} ⇒ z ∉ {case2}")
                    
                    can_sat_divide = True
                    for d in interval.must_divide:
                        input_intervals = [
                            {'symbol': sp.Symbol(f'x{i+1}'), 'must_divide': self.intervals[name].must_divide}
                            for i, name in enumerate(lhs_intervals)
                        ]
                        can_satisfy, model = interval.can_satisfy_divisibility_constraint(z_expr, d, input_intervals)
                        if not can_satisfy:
                            subcase['a'].append(f"z is not a multiple of {d} ⇒ z ∉ {case2}")
                            can_sat_divide = False
                    
                    can_avoid_divide = True
                    
                    for d in interval.must_divide:
                        input_intervals = [
                            {'symbol': sp.Symbol(f'x{i+1}'), 'must_divide': self.intervals[name].must_divide}
                            for i, name in enumerate(lhs_intervals)
                        ]
                        
                        can_avoid, model = interval.can_avoid_divisibility_constraint(z_expr, d, input_intervals)
                        if not can_avoid:
                            subcase['a'].append(f"z is a multiple of {d} ⇒ z ∉ {case2}")
                            can_avoid_divide = False
                        
                    solution_exists = not violates_lower and not violates_upper
                    solution_exists = not violates_integrality and not can_sat_divide and not can_avoid_divide
                    subcase[f"x_{len(lhs_intervals)+1}"]['in'][case2] = solution_exists
                    
                    if solution_exists:
                        output_verified = False

                output[colour_case].append(subcase)

        print(f"{self.statement}\n")
        pprint.pprint(output)
        print(f"\nAll cases led to contradiction?: {output_verified}")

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
                else:
                    pass
                    #print(f"{names[i]} and {names[j]} are disjoint.")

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
