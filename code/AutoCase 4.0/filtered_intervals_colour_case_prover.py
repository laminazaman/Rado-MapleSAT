# Now that the FilteredInterval class is available, re-run the prover definition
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
        # Assume all are feasible since we don't use divisibility of equation coefficients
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
        """
        if not self.covers_the_overall_interval(n):
            print("Partition does not seem to be correct!")
            exit(0)
        else:
            print("Partition is correct!")
        """
        return {c: self.generate_colour_cases(c) for c in self.colouring}

    def generate_proof(self, colour_cases):
        output = {}
        output_verified = True
        z = sp.Symbol('z', integer=True)

        for colour_case, cases in colour_cases.items():
            output[colour_case] = []

            for case in cases:
                lhs_intervals = case[0]
                z_min = sp.simplify(sum(self.intervals[name].get_bounds()[0] * self.equation[i]
                                        for i, name in enumerate(lhs_intervals)) / self.equation[-1])
                z_max = sp.simplify(sum(self.intervals[name].get_bounds()[1] * self.equation[i]
                                        for i, name in enumerate(lhs_intervals)) / self.equation[-1])

                subcase = {f"x_{i+1}": {
                    'in': name,
                    'range': self.intervals[name].get_bounds()
                } for i, name in enumerate(lhs_intervals)}

                subcase[f"x_{len(lhs_intervals)+1}"] = {
                    '>=': z_min,
                    '<=': z_max,
                    'in': {}
                }
                subcase['a'] = []

                for case2 in case[1]:
                    interval = self.intervals[case2]

                    violates_integrality, msg = interval.violates_integrality(z_min)
                    if violates_integrality: subcase['a'].append(f"{msg} ⇒ z ∉ {case2}")

                    violates_lower, lmsg = interval.violates_lower(z_max)
                    if violates_lower: subcase['a'].append(f"{lmsg} ⇒ z ∉ {case2}")

                    violates_upper, umsg = interval.violates_upper(z_min)
                    if violates_upper: subcase['a'].append(f"{umsg} ⇒ z ∉ {case2}")
                    
                    solution_exists = not violates_lower and not violates_upper
                    """
                    if solution_exists == True:
                        print(case2, sp.expand(z_min), self.intervals[case2].get_bounds()[1])
                        a = sp.Symbol('a', integer=True, positive=True)
                        expr = a**4 + 3*a**3 - a**2 - 6*a + 1
                        print(sp.solveset(expr > 0, a, domain=sp.S.Integers))
                    """
                    if solution_exists:
                        print(sp.expand(z_min), sp.expand(interval.get_bounds()[1]), interval.violates_upper(z_min))



                    """
                    z_expr = z_min
                    violates_div, msg = interval.violates_div(z_expr) 
                    if violates_div: subcase['a'].append(f"{msg} ⇒ z ∉ {case2}")

                    

                    contained = interval.contains(z_expr)

                    with sp.assuming(*self.assumptions):
                        is_contained = sp.ask(contained)

                    if is_contained is False:
                        subcase['a'].append(f"{z_expr} ∉ {case2}")
                        solution_exists = False
                    elif is_contained is None:
                        subcase['a'].append(f"Could not decide containment of {z_expr} in {case2}")
                    """
                    subcase[f"x_{len(lhs_intervals)+1}"]['in'][case2] = solution_exists
                    if solution_exists:
                        output_verified = False

                output[colour_case].append(subcase)

        print(f"{self.statement}\n")
        pprint.pprint(output)
        print(f"\nAll cases led to contradiction?: {output_verified}")

    def covers_the_overall_interval(self, n):
        total_size = sum(self.intervals[name].symbolic_size() for name in self.intervals)
        disjoint = True

        interval_bounds = [(name, self.intervals[name].get_bounds()) for name in self.intervals]
        interval_bounds = sorted(interval_bounds, key=lambda x: x[1][0])

        for i in range(len(interval_bounds) - 1):
            _, (a1, b1) = interval_bounds[i]
            _, (a2, b2) = interval_bounds[i + 1]
            if sp.simplify(b1 + 1 != a2):
                disjoint = False
                print(f"Overlap or gap between {interval_bounds[i][0]} and {interval_bounds[i+1][0]}")

        return sp.simplify(total_size == n) and disjoint
