# a(x − y) = (a − 1)z
# SymPy: 250, Z3: 910
# max = 1, |S| = ?, time = ?

import sympy as sp
from z3 import *

a = sp.symbols('a', integer = True)
a0 = 16

lower = 1
upper = a**3 + (a - 1)**2

S0 = {1, a - 1, a, a + 1, a**2 - 1, a**2, a**2 + 1, a**3, a**3 + (a - 1)**2}
G0 = {1, a - 1, a, (a - 1)**2, a**2}

"""
def is_polynomial_nonnegative(expr):
    roots = sp.solve(expr, a)
    roots = [r.evalf() for r in roots if r.is_real]
    roots = [-sp.oo] + roots + [sp.oo]

    for i in range(len(roots) - 1):
        left = roots[i]
        right = roots[i + 1]

        if left == -sp.oo and right != sp.oo:
            mid = right - 1
        elif left != -sp.oo and right == sp.oo:
            mid = left + 1
        elif left == -sp.oo and right == sp.oo:
            mid = a0
        else:
            mid = (left + right) / 2

        if right > a0:
            if expr.subs(a, mid) < 0:
                return False
            
    return True

def bounded_integer_polynomial(r):
    lower_polynomial = sp.expand(r - lower)
    upper_polynomial = sp.expand(upper - r)

    if not is_polynomial_nonnegative(lower_polynomial):
        return False
    if not is_polynomial_nonnegative(upper_polynomial):
        return False
    
    return True
"""

def bounded_integer_polynomial(r):
    s = Solver()
    cond = Exists(a, And(a >= a0, Or(r < lower, r > upper)))
    s.add(cond)
    return s.check() != sat

def find_polynomials(S0, G0, max):
    S = S0
    G = G0

    for i in range(1, max + 1):
        print(i)
        temp = set()

        for p in S:
            for q in S:
                quo, rem = sp.div(p - q, a - 1)
                quo = sp.expand(quo)
                if bounded_integer_polynomial(quo) and rem == 0:
                    G.add(quo)

        for p in S:
            for q in G:
                r = sp.expand(p + (a - 1) * q)
                if bounded_integer_polynomial(r):
                    temp.add(r)
                r = sp.expand(p - (a - 1) * q)
                if bounded_integer_polynomial(r):
                    temp.add(r)

        S = S.union(temp)

    C = set()
    temp = set()

    for p in S:
        for q in S:
            x = sp.expand(p)
            y = sp.expand(p - (a - 1) * q)
            z = sp.expand(a * q)
            if bounded_integer_polynomial(x) and bounded_integer_polynomial(y) and bounded_integer_polynomial(z):
                temp.add(x)
                temp.add(y)
                temp.add(z)
                C.add((x, y, z))

    S = S.union(temp)
    print(len(S))
    return S, C

print(find_polynomials(S0, G0, 1))