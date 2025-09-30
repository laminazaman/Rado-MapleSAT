# a(x − y) = (a − 1)z

import sympy as sp

a = sp.symbols('a', real = True)
a0 = 16

lower = 1
upper = a**3 + (a - 1)**2

S0 = {1, a - 1, a, a + 1, a**2 - 1, a**2, a**2 + 1, a**3, a**3 + (a - 1)**2}
G0 = {1, a - 1, a, (a - 1)**2, a**2}

def is_polynomial_nonnegative(eqn):
    # roots = sp.real_roots(eqn, a)
    roots = sp.solve(eqn, a)
    roots = [r for r in roots if r.is_real]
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
            if eqn.subs(a, mid) < 0:
                return False
            
    return True

def bounded_integer_polynomial(r):
    lower_polynomial = sp.simplify(r - lower)
    upper_polynomial = sp.simplify(upper - r)

    if is_polynomial_nonnegative(lower_polynomial) == False:
        return False
    if is_polynomial_nonnegative(upper_polynomial) == False:
        return False
    
    return True

def find_polynomials(S0, G0, max):
    S = S0
    G = G0

    for i in range(1, max + 1):
        print(i)
        temp = set()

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
                    temp.add(r)
                r = sp.simplify(p - (a - 1) * q)
                if bounded_integer_polynomial(r):
                    temp.add(r)

        S = S.union(temp)

    C = set()
    temp = set()

    for p in S:
        for q in S:
            x = p
            y = sp.simplify(p - (a - 1) * q)
            z = sp.simplify(a * q)
            if bounded_integer_polynomial(x) and bounded_integer_polynomial(y) and bounded_integer_polynomial(z):
                temp.add(x)
                temp.add(y)
                temp.add(z)
                C.add((x, y, z))

    S = S.union(temp)

    return S, C

# print(bounded_integer_polynomial(a**3 + (a)**2))
print(find_polynomials(S0, G0, 3))