import sympy as sp
import random

class PolynomialGenerator:
    def __init__(self, props):
        self.poly = sp.simplify(props['upper_bound_polynomial'])
        self.a = sp.symbols(props['symbol'])
        self.a_min = props['symbol_min']
        self.num_polynomials = props['num_polynomials']
        self.max_degree = props['max_degree']
        self.polynomials = list()
        self.solutions = list()

    # Function to generate random polynomials of given degree
    def generate_polynomial(self):
        # Randomly choose degree of polynomial
        degree = random.randint(1, self.max_degree)  

        # Generate random coefficients
        coeffs = [random.randint(0, 5) for _ in range(degree + 1)]
        
        # Construct the polynomial
        poly = sum(coeffs[i] * self.a**i for i in range(degree + 1))  

        return sp.simplify(poly)

    # Function to check if a polynomial is bounded between 1 and upper bound
    def is_bounded(self, poly):
        lower = 1
        
        for a_value in range(self.a_min, self.a_min + 25):
            # Substitute a specific value of a into the polynomial
            poly_value = sp.simplify(poly).subs(self.a, a_value)
            upper_bound = self.poly.subs(self.a, a_value)
            if not (lower <= poly_value <= upper_bound):
                return False
        return True

    # Generate a set of polynomials bounded between 1 and upper_bound
    def generate_bounded_polynomials(self):        
        while len(self.polynomials) < self.num_polynomials:
            poly = self.generate_polynomial()
            if self.is_bounded(poly):
                self.polynomials.append(poly)
        return self.polynomials

    def generate_solutions(self):
        a = sp.symbols("a")
        P = list()
        for i in range(len(self.polynomials)):
            for j in range(len(self.polynomials)):
                x = self.polynomials[i]
                y = self.polynomials[j]
                z = a*x + y

                if self.is_bounded(z):
                    if z not in set(self.polynomials):
                        self.solutions.append([i, j, len(self.polynomials)+len(P)])
                        P.append(z)
                    else:
                        for k in range(len(self.polynomials)):
                            if self.polynomials[k] == z:
                                self.solutions.append([i, j, k]) 
                
        self.polynomials = self.polynomials + P                
        return self.polynomials, self.solutions

