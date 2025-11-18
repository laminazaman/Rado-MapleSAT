import sympy as sp

m = sp.symbols('m', integer = True)

def read_polynomials(file):
    S = set()
    f = open(file, 'r')
    for line in f:
        poly = sp.sympify(line.strip(), locals = {'m': m})
        S.add(poly)
    f.close()
    return S

S1 = read_polynomials("S.txt")
S2 = read_polynomials("genSchurPolynomials.txt")

f = open("compare.txt", 'w')

f.write("Polynomials in S.txt but not in genSchurPolynomials.txt:\n\n")

for s1 in S1:
    if s1 not in S2:
        f.write(str(s1) + "\n")

f.write("\nPolynomials in genSchurPolynomials.txt but not in S.txt:\n\n")

for s2 in S2:
    if s2 not in S1:
        f.write(str(s2) + "\n")

f.close()