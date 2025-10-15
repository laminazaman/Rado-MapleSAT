from z3 import *

a = Int('a')
a0 = 1

lower = 1
upper = a**3 + a**2

r = a + 2

def bounded_integer_polynomial(r):
    s = Solver()
    cond = Exists(a, And(a >= a0, Or(r < lower, r > upper)))
    s.add(cond)
    return s.check() != sat

print(bounded_integer_polynomial(r))