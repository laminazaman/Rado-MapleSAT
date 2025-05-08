import sympy as sp
from symbolic_size import SymbolicSize, simplify_floor_by_degree
from filtered_interval import FilteredInterval

a = sp.Symbol("a", integer=True)
assumptions = [sp.Ge(a, 7), sp.Ne(sp.Mod(a, 2), 0)]

def test_D():
    D = FilteredInterval([a], assumptions)
    D.set_bounds(a, a**4 + a**3 - a)
    D.add_must_divide(a)
    D.add_must_not_divide(a**2)
    return SymbolicSize(D).compute()

def test_Rl():
    Rl = FilteredInterval([a], assumptions)
    Rl.set_bounds(1, a**3 * (a + 1) - 1)
    Rl.set_format_expression(a*(a+1)*sp.Symbol("i") + a*sp.Symbol("j") + sp.Symbol("k"), ["i", "j", "k"])
    Rl.set_format_ranges({"i": ("0", "a**2 - 1"), "j": ("0", "a"), "k": ("2*(j//2)+1", "a-1")})
    Rl.add_must_not_divide(a)
    return SymbolicSize(Rl).compute()

def test_Rr1():
    Rr1 = FilteredInterval([a], assumptions)
    Rr1.set_bounds(a**4, a**4)
    Rr1.set_format_expression(sp.Symbol("i") * a**4, ["i"])
    Rr1.set_format_ranges({"i": ("1", "1")})
    Rr1.add_must_divide(a**2)
    return SymbolicSize(Rr1).compute()

def test_Rr2():
    Rr2 = FilteredInterval([a], assumptions)
    Rr2.set_bounds(a**2, a**4 - a**2)
    Rr2.set_format_expression(sp.Symbol("i") * a**3 + sp.Symbol("j") * a**2, ["i", "j"])
    Rr2.set_format_ranges({"i": ("0", "a - 1"), "j": ("i + 1", "a - 1")})
    Rr2.add_must_divide(a**2)
    Rr2.add_must_not_divide(a**3)
    return SymbolicSize(Rr2).compute()

def test_Rr3():
    Rr3 = FilteredInterval([a], assumptions)
    Rr3.set_bounds(a**3 + a**2, a**4 - a**2)
    Rr3.set_format_expression(sp.Symbol("i") * a**3 + sp.Symbol("i") * a**2, ["i"])
    Rr3.set_format_ranges({"i": ("1", "(a - 1)//2")})
    Rr3.add_must_divide(a**2)
    Rr3.add_must_not_divide(a**3)
    return SymbolicSize(Rr3).compute()

def test_Bl():
    Bl = FilteredInterval([a], assumptions)
    Bl.set_bounds(1, a**3 * (a + 1) - 1)
    Bl.set_format_expression(a*(a+1)*sp.Symbol("i") + a*sp.Symbol("j") + sp.Symbol("k"), ["i", "j", "k"])
    Bl.set_format_ranges({"i": ("0", "a**2 - 1"), "j": ("0", "a"), "k": ("1", "2*(j//2)")})
    Bl.add_must_not_divide(a)
    return SymbolicSize(Bl).compute()

def test_Br1():
    Br1 = FilteredInterval([a], assumptions)
    Br1.set_bounds(a**4 + a**2, a**4 + a**3 - a**2)
    Br1.set_format_expression(a**4 + sp.Symbol("i") * a**2, ["i"])
    Br1.set_format_ranges({"i": ("1", "a - 1")})
    Br1.add_must_divide(a**2)
    return SymbolicSize(Br1).compute()

def test_Br2():
    Br2 = FilteredInterval([a], assumptions)
    Br2.set_bounds(a**3, a**4 - 2 * a**2)
    Br2.set_format_expression(sp.Symbol("i") * a**3 + sp.Symbol("j") * a**2, ["i", "j"])
    Br2.set_format_ranges({"i": ("1", "a - 1"), "j": ("0", "i - 1")})
    Br2.add_must_divide(a**2)
    return SymbolicSize(Br2).compute()

def test_Br3():
    Br3 = FilteredInterval([a], assumptions)
    Br3.set_bounds(a**4 / 2 + a**2 / 2 + a**3, a**4 - a**2)
    Br3.set_format_expression(sp.Symbol("i") * a**3 + sp.Symbol("i") * a**2, ["i"])
    Br3.set_format_ranges({"i": ("(a + 1)//2", "a - 1")})
    Br3.add_must_divide(a**2)
    return SymbolicSize(Br3).compute()

# Run all
if __name__ == "__main__":
    intervals = {
        "D": test_D(),
        "Rl": test_Rl(),
        "Rr1": test_Rr1(),
        "Rr2": test_Rr2(),
        "Rr3": test_Rr3(),
        "Bl": test_Bl(),
        "Br1": test_Br1(),
        "Br2": test_Br2(),
        "Br3": test_Br3(),
    }

    for name, size in intervals.items():
        print(f"{name} size: {size}")

    total = sum(intervals.values())
    total = simplify_floor_by_degree(sp.expand(sp.simplify(total)), a)
    print(f"Total size: {total}")
