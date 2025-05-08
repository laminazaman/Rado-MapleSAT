import sympy as sp
from symbolic_size import SymbolicSize, simplify_floor_by_degree
from filtered_interval import FilteredInterval

# Symbolic variable and assumptions
a = sp.Symbol('a', integer=True, positive=True)

def test_D1():
    D1 = FilteredInterval([a], bounds=(1, a))
    size = SymbolicSize(D1).compute()
    return size

def test_D2():
    D2 = FilteredInterval([a], bounds=(a**2 + 2*a + 1, a**2 + 3*a))
    size = SymbolicSize(D2).compute()
    return size

def test_D3():
    D3 = FilteredInterval([a], bounds=(a**3 + 4*a**2 + 4*a + 1, a**3 + 4*a**2 + 5*a))
    size = SymbolicSize(D3).compute()
    return size

def test_D4():
    D4 = FilteredInterval([a], bounds=(a**3 + 5*a**2 + 6*a + 1, a**3 + 5*a**2 + 7*a))
    size = SymbolicSize(D4).compute()
    return size

def test_R1():
    R1 = FilteredInterval([a], bounds=(a + 1, a**2 + 2*a))
    size = SymbolicSize(R1).compute()
    return size

def test_R2():
    R2 = FilteredInterval([a], bounds=(a**3 + 4*a**2 + 5*a + 1, a**3 + 5*a**2 + 6*a))
    size = SymbolicSize(R2).compute()
    return size

def test_B1():
    B1 = FilteredInterval([a], bounds=(a**2 + 3*a + 1, a**3 + 4*a**2 + 4*a))
    size = SymbolicSize(B1).compute()
    return size

# Run all tests
if __name__ == "__main__":
    d1_size = test_D1()
    print(f"D1 size: {d1_size}")
    d2_size = test_D2()
    print(f"D2 size: {d2_size}")
    d3_size = test_D3()
    print(f"D3 size: {d3_size}")
    d4_size = test_D4()
    print(f"D4 size: {d4_size}")
    r1_size = test_R1()
    print(f"R1 size: {r1_size}")
    r2_size = test_R2()
    print(f"R2 size: {r2_size}")
    b1_size = test_B1()
    print(f"B1 size: {b1_size}")

    total = d1_size + d2_size + d3_size + d4_size
    total = total + r1_size + r2_size
    total = total + b1_size
    total = simplify_floor_by_degree(sp.expand(sp.simplify(total)), a)
    print(f"Total: {total}")