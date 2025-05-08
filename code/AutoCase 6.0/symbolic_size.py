import sympy as sp

class SymbolicSize:
    def __init__(self, interval):
        self.interval = interval

    def compute(self):
        size = (self._format_based_size() if self._has_format()
                else self._regular_interval_size())

        size = self._subtract_excluded_intervals(size)
        return sp.simplify(size)
        
    def simplify_floors_for_positive_a(self, expr, a):
        # Define a pattern for floor(-1 / a**n)
        floor_pattern = sp.Wild('floor_arg', properties=[
            lambda x: x.is_Pow and x.base == a and x.exp.is_Integer and x.exp > 0
        ])

        # Replace floor(-1/a^n) with -1
        expr = expr.replace(
            lambda e: isinstance(e, sp.floor) and e.args[0].match(-1 / floor_pattern),
            lambda e: -1
        )

        return sp.simplify(expr)

    def _has_format(self):
        return (self.interval.format_expr and
                self.interval.format_vars and
                self.interval.format_ranges)

    def _format_based_size(self):
        vars_order = list(self.interval.format_vars)

        def nested_sum(depth=0):
            if depth == len(vars_order):
                return 1
            var = vars_order[depth]
            lo, hi = self._clean_expr(self.interval.format_ranges[var])
            return sp.Sum(nested_sum(depth + 1), (var, lo, hi))

        try:
            return sp.simplify(nested_sum().doit())
        except Exception:
            return nested_sum()

    def _regular_interval_size(self):
        if self.interval.lower is None or self.interval.upper is None:
            return None

        base = sp.ceiling(self.interval.lower)
        top = sp.floor(self.interval.upper)
        total = top - base + 1

        if self.interval.must_divide:
            lcm = sp.lcm(self.interval.must_divide)
            count_div = self._count_multiples(base, top, lcm)
        else:
            count_div = total

        count_excl = sum(
            self._count_multiples(base, top, d)
            for d in self.interval.must_not_divide
        )
        return sp.simplify(count_div - count_excl)
        

    def _count_multiples(self, lo, hi, d):
        return sp.floor(hi / d) - sp.floor((lo - 1) / d)

    def _clean_expr(self, bound_tuple):
        lo = sp.sympify(bound_tuple[0])
        hi = sp.sympify(bound_tuple[1])
        return (
            lo.replace(sp.floor, lambda x: x) if lo.has(sp.floor) else lo,
            hi.replace(sp.floor, lambda x: x) if hi.has(sp.floor) else hi,
        )

    def _subtract_excluded_intervals(self, size):
        if hasattr(self.interval, 'excluded_intervals'):
            for excl in self.interval.excluded_intervals:
                excl_size = SymbolicSize(excl).compute()
                if excl_size is not None:
                    size -= excl_size
        return size
