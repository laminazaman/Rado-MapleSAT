import sympy as sp
from itertools import product
from interval import Interval
from divisibility import Divisibility
import pprint
from functools import cmp_to_key


class SeqIntervalsColorCaseProver:
    def __init__(self):
        self.intervals = dict()
        self.colouring = dict()
        self.equation = list()
        self.divisibility = Divisibility({})
        self.statement = ""
        self.assumptions = None 

    def clear(self):
        self.intervals.clear()
        self.colouring.clear()
        self.equation.clear()

    def set_assumptions(self, assumptions):
        self.assumptions = assumptions

    def add_interval(self, name, interval):
        self.intervals[name] = interval
        self.intervals[name].set_assumptions(self.assumptions)

    def add_interval_to_colour(self, c, name):
        if c not in self.colouring:
            self.colouring[c] = [name]
        else:
            self.colouring[c].append(name)
    
    def add_intervals_to_colour(self, c, names):
        for name in names:
            self.add_interval_to_colour(c, name)

    def get(self):
        return {
            'intervals': {interval: self.intervals[interval].get() for interval in self.intervals},
            'colouring': self.colouring,
            'equation': self.equation,
        }        

    def set_equation(self, eq):
        self.equation = eq

    def set_statement(self, statement):
        self.statement = statement

    def generate_variable_containments(self, m, t):
        return list(product(range(t), repeat=m-1))    

    def inequality_holds(self, inequality):
        try:
            simplified = sp.simplify(sp.And(inequality, *self.assumptions))
            if simplified is True:
                return True
            elif simplified is False:
                return False
            else:
                implication = sp.Implies(*self.assumptions, inequality)
                return implication.simplify() is True

        except Exception as e:
            print("Undecidable:", e)
            return None 

    def is_feasible(self, col, containment):
        for i in range(len(containment)):
            eq_denom = sp.denom(self.equation[i])
            if eq_denom != 1:
                interval = self.intervals[self.colouring[col][containment[i]]].get()
                if (eq_denom, False) in interval['divitems']:
                    return False
        return True

    def generate_colour_cases(self, col):
        m = len(self.equation)
        t = len(self.colouring[col])
        containments = self.generate_variable_containments(m, t)
        cases = []
        for c in containments:
            if not self.is_feasible(col, c):
                continue
            lhs_intervals = [self.colouring[col][c[i]] for i in range(len(c))]
            earliest_interval = sorted(lhs_intervals)[0]
            z_intervals = [self.colouring[col][i] for i in range(t) if self.colouring[col][i] >= earliest_interval]
            cases.append([tuple(lhs_intervals), z_intervals])
        return cases

    def generate_cases(self, n):
        
        if not self.covers_the_overall_interval(n):
            print("Partition does not seem to be correct!")
            exit(0)
        else:
            print("Partition is correct!")
        
        return {c: self.generate_colour_cases(c) for c in self.colouring}

    def generate_proof(self, colour_cases):
        output = dict()
        output_verified = True
        for colour_case in colour_cases:
            output[colour_case] = []
            for case in colour_cases[colour_case]:
                lhs_intervals = case[0]

                z_min = sp.simplify(sp.Add(*[
                    self.intervals[lhs_intervals[i]].get_min() * self.equation[i] for i in range(len(lhs_intervals))
                ]) / self.equation[-1])

                z_max = sp.simplify(sp.Add(*[
                    self.intervals[lhs_intervals[i]].get_max() * self.equation[i] for i in range(len(lhs_intervals))
                ]) / self.equation[-1])


                subcase = dict()
                for i in range(1, len(lhs_intervals)+1):
                    subcase[f"x_{i}"] = {
                        'in': lhs_intervals[i-1], 
                        'range': self.intervals[lhs_intervals[i-1]].get()['interval']
                    }

                subcase[f"x_{len(lhs_intervals)+1}"] = {
                    '>=': z_min,
                    '<=': z_max,
                    'in': dict()
                }
                subcase['a'] = []

                for case2 in case[1]:
                    interval = self.intervals[case2]
                    z_min_violates = interval.above_the_upper_bound(z_min)
                    z_max_violates = interval.below_the_lower_bound(z_max)
                    
                    solution_exists = sp.Not(z_min_violates) & sp.Not(z_max_violates)
                    
                    if z_min_violates == True:
                        subcase['a'].append(f"x_{len(lhs_intervals)+1} ≥ {z_min} > max({case2})")

                    if z_max_violates == True:
                        subcase['a'].append(f"x_{len(lhs_intervals)+1} ≤ {z_max} < min({case2})")

                    satisfies, item = self.divisibility.satisfies(z_min, interval.get_divitems())
                    if not satisfies:
                        text = "not an integer multiple" if item[1] else "an integer multiple"
                        subcase['a'].append(f"{z_min} is {text} of {item[0]}")
                    solution_exists &= satisfies

                    constraint = interval.constraint
                    if constraint is not None:
                        is_sat = constraint.satisfied(z_min)
                        if constraint.to_be_satisfied and not is_sat:
                            subcase['a'].append(f"{z_min} does not match {constraint.function}")
                            solution_exists &= False
                        elif not constraint.to_be_satisfied and is_sat:
                            subcase['a'].append(f"{z_min} matches forbidden format {constraint.function}")
                            solution_exists &= False

                    if interval.constraints is not None:
                        for c in interval.constraints:
                            if not c.satisfied(z_min):
                                subcase['a'].append(f"{z_min} fails to satisfy constraints")
                                solution_exists &= False

                    if not self.divisibility.is_integral(z_min):
                        subcase['a'].append("z is not an integer")
                        solution_exists &= False

                    if not self.divisibility.rhs_is_integral(self.equation[-1], interval.get_divitems()):
                        subcase['a'].append("The RHS is not an integer")
                        solution_exists &= False

                    subcase[f"x_{len(lhs_intervals)+1}"]['in'][case2] = solution_exists
                    a = sp.Symbol('a', real=True)
                    solution_exists = sp.simplify(self.inequality_holds(solution_exists))
                    if solution_exists:
                        output_verified = False

                output[colour_case].append(subcase)

        print(f"{self.statement}\n")
        pprint.pprint(output)
        print(f"\nAll cases led to contradiction?: {output_verified}")

    def intervals_disjoint(self, i1, i2, symbol, condition):
        x = sp.Symbol('x', integer=True)
        overlap_condition = sp.And(x >= i1.start, x <= i1.end, x >= i2.start, x <= i2.end)
        try:
            result = sp.reduce_inequalities([overlap_condition, *condition])
            return result == False  
        except:
            return None  

    def compute_filtered_interval_size(self, interval):
        start, end = interval.get_interval()
        base_size = end - start + 1

        must_divide = [d for d, required in interval.get_divitems() if required]
        must_not_divide = [d for d, required in interval.get_divitems() if not required]

        # Estimate "multiples" count symbolically for must_divide (LCM)
        M = sp.lcm(must_divide) if must_divide else 1
        div_count = sp.floor(end / M) - sp.ceiling(start / M) + 1 if must_divide else 0

        # Estimate count of forbidden multiples
        excluded = 0
        for n in must_not_divide:
            excluded += sp.floor(end / n) - sp.ceiling(start / n) + 1

        # Final symbolic estimate
        return sp.simplify(base_size - excluded) if must_divide == [] else sp.simplify(div_count - excluded)


    def covers_the_overall_interval(self, n):
        a = sp.Symbol('a', integer=True)
        #condition = self.condition 

        colours = list(self.colouring.keys())
        colour_sets = dict()
        all_sets = []

        for colour in colours:
            colour_set = sp.FiniteSet()
            for name in self.colouring[colour]:
                interval = self.intervals[name]
                start = interval.get_min()
                end = interval.get_max()
                symbolic_range = sp.Interval(start, end)
                colour_set = colour_set.union(symbolic_range)

            colour_sets[colour] = colour_set
            all_sets.append(colour_set)
   
        total = 0
        for iv in self.intervals:
            total += self.compute_filtered_interval_size(self.intervals[iv])
        sum_matches = sp.simplify(total) == sp.simplify(n)
        # Check pairwise disjointness (symbolically)
        disjoint = True
        for i in range(len(all_sets)):
            for j in range(i + 1, len(all_sets)):
                I, J = all_sets[i], all_sets[j]
                if isinstance(I, sp.Interval) and isinstance(J, sp.Interval):
                    if not self.intervals_disjoint(I, J, a, self.assumptions):
                        disjoint = False
        return sum_matches and disjoint

