from sympy import symbols, Eq, simplify, solve, Interval, And

class IntervalChecker:
    def __init__(self):
        self.intervals = {}
    
    def add_interval(self, name, interval):
        self.intervals[name] = interval

    def check_in_interval(self, value, interval_name, a, threshold):
        if interval_name not in self.intervals:
            raise ValueError(f"Interval {interval_name} does not exist.")
        interval = self.intervals[interval_name]

        # Check if the value is within the interval
        lower_bound_check = self.within_lower_bound(value, interval_name, a, threshold)
        upper_bound_check = self.within_upper_bound(value, interval_name, a, threshold)
        return (lower_bound_check and upper_bound_check)

    def within_lower_bound(self, exp, interval_name, a, threshold):
        interval = self.intervals[interval_name]
        texp = simplify(exp - interval.start)
        if texp.subs(a, threshold) >= 0:
            return True
        return False

    def within_upper_bound(self, exp, interval_name, a, threshold):
        interval = self.intervals[interval_name]
        texp = simplify(interval.end - exp)
        if texp.subs(a, threshold) >= 0:
            return True
        return False

    
