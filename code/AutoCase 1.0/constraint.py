import sympy as sp

class Constraint:
    def __init__(self, function, ranges, to_be_satisfied, subs):
        self.function = function
        self.ranges = ranges
        self.to_be_satisfied = to_be_satisfied
        self.subs = subs
    
    def get(self):
        return {
            'function': self.function,
            'ranges': self.ranges,
            'to_be_satisfied': self.to_be_satisfied
        }

    def get_items(self, exp):
        items = {}
        terms = exp.as_ordered_terms()
        for term in terms:
            coeff_mul = term.as_coeff_Mul()
            items[str(coeff_mul[1])] = coeff_mul[0]
        return items
    
    def get_matched_items(self, items):
        matched_items = dict()
        for item in items:
            matched_items[item] = items[item]
        for fun in self.function:
            if fun not in matched_items:
                matched_items[fun] = 0
                items[fun] = 0
        return matched_items, (len(items)==len(matched_items))

    def satisfied(self, exp):
        items = self.get_items(exp)
        matched_items, valid = self.get_matched_items(items)
        if not valid:
            return False

        bounds = self.ranges
        current_subs = self.subs
        for exp, coeff in matched_items.items():
            if exp in self.function:
                coeff_exp = self.function[exp]
                if isinstance(coeff_exp, int):
                    if coeff != coeff_exp:
                        return False
                else:            
                    if coeff_exp in bounds:
                        bound = bounds[coeff_exp]
                        bound_subs = [
                            bound[0].subs(current_subs) if not isinstance(bound[0], int) else bound[0], 
                            sp.simplify(bound[1]).subs(current_subs)
                            ]
                        current_subs.update({coeff_exp: coeff})
                        if not (bound_subs[0] <= coeff <= bound_subs[1]):
                            return False
        return True

