from sympy import symbols, Eq, simplify, solve, Interval, And

class IntervalChecker:
    def __init__(self):
        self.intervals = {}
        self.zero_modulo_filters = {}
        self.nonzero_modulo_filters = {}
    
    def add_interval(self, name, interval, zero_modulo_filter=None, nonzero_modulo_filter=None):
        self.intervals[name] = interval
        self.zero_modulo_filters[name] = zero_modulo_filter
        self.nonzero_modulo_filters[name] = nonzero_modulo_filter

    def check_in_interval(self, value, interval_name, substitution):
        if interval_name not in self.intervals:
            raise ValueError(f"Interval {interval_name} does not exist.")
        interval = self.intervals[interval_name]

        # Check if the value is within the interval
        lower_bound_check = self.within_lower_bound(value, interval_name, substitution)
        upper_bound_check = self.within_upper_bound(value, interval_name, substitution)
        return (lower_bound_check and upper_bound_check)

    def within_lower_bound(self, exp, interval_name, substitution):
        interval = self.intervals[interval_name]
        texp = simplify(exp - interval.start)
        if texp.subs(substitution) >= 0:
            return True
        return False

    def within_upper_bound(self, exp, interval_name, substitution):
        interval = self.intervals[interval_name]
        texp = simplify(interval.end - exp)
        if texp.subs(substitution) >= 0:
            return True
        return False
        

    
