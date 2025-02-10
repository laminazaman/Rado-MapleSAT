import sympy as sp
from itertools import product
from interval import Interval
from divisibility import Divisibility
import pprint

class ColorCaseProver:
    def __init__(self):
        self.intervals = dict()
        self.colouring = dict()
        self.equation = list()
        self.divisibility = Divisibility()

    def clear(self):
        self.intervals.clear()
        self.colouring.clear()
        self.equation.clear()

    def add_interval(self, name, interval):
        self.intervals[name] = interval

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

    def generate_variable_containments(self, m, t):
        # Generate all possible containments of (m-1) variables among t sets
        containments = list(product(range(t), repeat=m-1))    
        return containments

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
            if self.is_feasible(col, c) == False:
                continue
            lhs_intervals = [self.colouring[col][c[i]] for i in range(len(c))]
            earliest_interval = sorted(lhs_intervals)[0]
            z_intervals = [self.colouring[col][i] for i in range(len(self.colouring[col])) if self.colouring[col][i]>=earliest_interval]
            case = [lhs_intervals, z_intervals]
            cases.append(case)
        return cases

    def generate_cases(self):
        colours = list(self.colouring.keys())
        cases = {
            i : self.generate_colour_cases(colours[i]) for i in range(len(colours))
        }        
        return cases


    def generate_proof(self, colour_cases):
        output = dict()
        output_verified = True
        for colour_case in colour_cases:
            output[colour_case] = []
            for case in colour_cases[colour_case]:
                lhs_intervals = case[0]

                z_min_array = [self.intervals[lhs_intervals[i]].get_min() * self.equation[i] for i in range(len(lhs_intervals))]
                z_min = sp.simplify(sp.Add(*z_min_array) / self.equation[-1])

                z_max_array = [self.intervals[lhs_intervals[i]].get_max() * self.equation[i] for i in range(len(lhs_intervals))]
                z_max = sp.simplify(sp.Add(*z_max_array) / self.equation[-1])
        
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
                    interval = self.intervals[case2].get()['interval']
                    solution_exists = True
                    divisibility_check = True
                    non_divisibility_check = True

                    z_min_above_the_upper_bound = self.intervals[case2].above_the_upper_bound(z_min)
                    if z_min_above_the_upper_bound == True:
                        end = self.intervals[case2].get_max()
                        argument = f"x_{len(lhs_intervals)+1} not in {case2}: x_{len(lhs_intervals)+1} >= {z_min} > {end} = max({case2})"
                        subcase['a'].append(argument)

                    solution_exists = solution_exists & (not z_min_above_the_upper_bound)

                    z_max_below_the_lower_bound = self.intervals[case2].below_the_lower_bound(z_max)
                    if z_max_below_the_lower_bound == True:
                        start = self.intervals[case2].get_min()
                        argument = f"x_{len(lhs_intervals)+1} not in {case2}: x_{len(lhs_intervals)+1} <= {z_max} < {start} = min({case2})"
                        subcase['a'].append(argument)

                    solution_exists = solution_exists & (not z_max_below_the_lower_bound)

                    case2_divitems = self.intervals[case2].get_divitems()
                    z_min_divisible_by = True
                    for item in case2_divitems:
                        if item[1] == True and sp.simplify(sp.Mod(z_min, item[0])) != 0:
                            z_min_divisible_by = False
                            divby = item[0]
                            argument = f"x_{len(lhs_intervals)+1} not in {case2}: {z_min} is not divisible by {divby}"
                            subcase['a'].append(argument)

                    solution_exists = solution_exists & (z_min_divisible_by)            

                    z_min_not_divisible_by = True
                    for item in case2_divitems:
                        if item[1] == False and sp.simplify(sp.Mod(z_min, item[0])) == 0:
                            z_min_not_divisible_by = False
                            divby = item[0]
                            argument = f"x_{len(lhs_intervals)+1} not in {case2}: {z_min} is divisible by {divby}"
                            subcase['a'].append(argument)

                    solution_exists = solution_exists & (z_min_not_divisible_by)


                    rhs_is_integer = self.divisibility.rhs_is_integral(self.equation[-1], case2_divitems)

                    if rhs_is_integer == False:
                        argument = f"The RHS is not an integer"
                        subcase['a'].append(argument)
                    solution_exists = solution_exists & (rhs_is_integer)
         
                    subcase[f'x_{len(lhs_intervals)+1}']['in'][case2] = solution_exists
                    if subcase[f'x_{len(lhs_intervals)+1}']['in'][case2] == True:
                        output_verified = False
                
                output[colour_case].append(subcase)

        pprint.pprint(output)
        print(f"All cases led to contradiction to the assumption that a monochromatic solution exists: {output_verified}")


    