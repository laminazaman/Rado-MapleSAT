# a(x − y) = (a − 1)z

import sympy as sp
from z3 import *

a = sp.symbols('a', integer = True)
a0 = 16

lower = 1
upper = a**3 + (a - 1)**2

S0 = {1, a - 1, a, a + 1, a**2 - 1, a**2, a**2 + 1, a**3, a**3 + (a - 1)**2}
G0 = {1, a - 1, a, (a - 1)**2, a**2}

def bounded_integer_polynomial(r):
    r_z3 = eval(str(r), {'a': Int('a')})
    lower_z3 = eval(str(lower), {'a': Int('a')})
    upper_z3 = eval(str(upper), {'a': Int('a')})

    s = Solver()
    cond = Int('a') >= a0, Or(r_z3 < lower_z3, r_z3 > upper_z3)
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
                if rem == 0 and bounded_integer_polynomial(quo):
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
    print(len(C))
    return S, C

print(find_polynomials(S0, G0, 1))