import sympy as sp
from interval import Interval
from divitems import DivItems


class Divisibility:
    def __init__(self):
        pass

    def rhs_is_integral(self, exp, divitems=None):
        texp = sp.simplify(exp)
        if texp.is_integer:
            return True
        else:
            if (divitems is None):
                return False
            else:
                for item in divitems:
                    if item[1]==True:
                        # Since z has item[0] as a factor 
                        sexp = sexp * item[0]
                        if sexp.is_integer:
                            return True
                return False