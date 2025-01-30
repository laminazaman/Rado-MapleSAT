from sympy import symbols, diff, solve, simplify

# Define the variable and function
a = symbols('a', real=True)
f = a**3 - 3*a + 5  # Example function

# Compute the first derivative
f_prime = diff(f, a)
print("First Derivative:", f_prime)

critical_points = solve(f_prime, a)
print("Critical Points:", critical_points)