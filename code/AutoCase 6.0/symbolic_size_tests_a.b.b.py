import sympy as sp
from symbolic_size import SymbolicSize, simplify_floor_by_degree
from filtered_interval import FilteredInterval

# Symbolic variables and assumptions
a, b = sp.symbols('a b', integer=True, positive=True)
assumptions = [
    a >= 4, b >= 3, a > b, 
    a**2 + a + b > b**2 + a * b, 
    sp.Eq(sp.Function("gcd")(a, b), 1, evaluate=False)
]

def test_R1():
    R1 = FilteredInterval([a, b], assumptions)
    R1.set_bounds(1, a * b)
    R1.add_must_not_divide(b)
    size = SymbolicSize(R1).compute()
    return size

def test_R2():
    R2 = FilteredInterval([a, b], assumptions)
    R2.set_bounds(b**2, b**2 * a)
    R2.add_must_divide(b**2)
    size = SymbolicSize(R2).compute()
    return size

def test_R3():
    R3 = FilteredInterval([a, b], assumptions)
    R3.set_bounds(a**3 + a**2 + (b + 1) * a + 1, a**3 + a**2 + (2 * b + 1) * a)
    size = SymbolicSize(R3).compute()
    return size

def test_B1():
    B1 = FilteredInterval([a, b], assumptions)
    B1.set_bounds(1, b**2 * a)
    B1.add_must_divide(b)
    B1.add_must_not_divide(b**2)
    size = SymbolicSize(B1).compute()
    return size

def test_B2():
    B2 = FilteredInterval([a, b], assumptions)
    B2.set_bounds(b**2 * a + b, b * a**2 + b * a)
    B2.add_must_divide(b)
    size = SymbolicSize(B2).compute()
    return size

def test_D1():
    D1 = FilteredInterval([a, b], assumptions)
    D1.set_bounds(b * a + 1, b * a**2 + b * a)
    D1.add_must_not_divide(b)
    size = SymbolicSize(D1).compute()
    return size

def test_D2():
    D2 = FilteredInterval([a, b], assumptions)
    D2.set_bounds(b * a**2 + b * a + 1, a**3 + a**2 + (b + 1) * a)
    size = SymbolicSize(D2).compute()
    return size

# Run all tests
if __name__ == "__main__":
    r1 = test_R1()
    print(f"R1 size: {r1}")
    r2 = test_R2()
    print(f"R2 size: {r2}")
    r3 = test_R3()
    print(f"R3 size: {r3}")
    b1 = test_B1()
    print(f"B1 size: {b1}")
    b2 = test_B2()
    print(f"B2 size: {b2}")
    d1 = test_D1()
    print(f"D1 size: {d1}")
    d2 = test_D2()
    print(f"D2 size: {d2}")

    total = r1 + r2 + r3 + b1 + b2 + d1 + d2
    total = simplify_floor_by_degree(sp.expand(sp.simplify(total)), a)
    total = simplify_floor_by_degree(sp.expand(sp.simplify(total)), b)
    print(f"Total size: {total}")
