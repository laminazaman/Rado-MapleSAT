# a(x − y) = (a − 1)z

import sympy as sp

a = sp.symbols('a', integer = True, positive = True)
a0 = 16

lower = 1
upper = a**3 + (a - 1)**2

S0 = {1, a - 1, a, a + 1, a**2 - 1, a**2, a**2 + 1, a**3, a**3 + (a - 1)**2}
G0 = {1, a - 1, a, (a - 1)**2, a**2}

def bounded_integer_polynomial(r):
    # to be completed
    return True

def find_polynomials(S0, G0, max):
    S = S0
    G = G0

    for i in range(1, max + 1):
        for p in S:
            for q in S:
                quo, rem = sp.div(p - q, a - 1)
                quo = sp.simplify(quo)
                if bounded_integer_polynomial(quo) and rem == 0:
                    G.add(quo)
        for p in S:
            for q in G:
                r = sp.simplify(p + (a - 1) * q)
                if bounded_integer_polynomial(r):
                    S.add(r)
                r = sp.simplify(p - (a - 1) * q)
                if bounded_integer_polynomial(r):
                    S.add(r)

    C = set()

    for p in S:
        for q in S:
            x = p
            y = sp.simplify(p - (a - 1) * q)
            z = sp.simplify(a * q)
            if bounded_integer_polynomial(x) and bounded_integer_polynomial(y) and bounded_integer_polynomial(z):
                S.add(x, y, z)
                C.add((x, y, z))

    return S, C

# print(bounded_integer_polynomial(a))
# print(find_polynomials(S0, G0, 3))