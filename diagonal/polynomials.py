import sympy as sp
from z3 import *
import sys

a = sp.symbols('a', integer = True)
a0 = int(sys.argv[1])

lower = sp.sympify(sys.argv[2], locals = {'a': a})
upper = sp.sympify(sys.argv[3], locals = {'a': a})

max = int(sys.argv[4])

S0_file = sys.argv[5]
G0_file = sys.argv[6]
S_file = sys.argv[7]
C_file = sys.argv[8]

def read_polynomials(file):
    S = set()
    f = open(file, 'r')
    for line in f:
        poly = sp.sympify(line.strip(), locals = {'a': a})
        S.add(poly)
    f.close()
    return S

S0 = read_polynomials(S0_file)
G0 = read_polynomials(G0_file)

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
    return S, C

S, C = find_polynomials(S0, G0, max)

f = open(S_file, 'w')
for s in S:
    f.write(str(s) + '\n')
f.close()

f = open(C_file, 'w')
for c in C:
    f.write(str(c) + '\n')
f.close()