from sympy import symbols, Eq, simplify, denom, linsolve, diophantine, isprime, div, solve

# Define symbolic variables
a = symbols('a', positive=True, integer=True)

ix_0, iy_0, iz_0 = symbols('ix_0 iy_0 iz_0', integer=True)
ix_1, iy_1, iz_1 = symbols('ix_1 iy_1 iz_1', integer=True)
ix_2, iy_2, iz_2 = symbols('ix_2 iy_2 iz_2', integer=True)
jx_1, jy_1, jz_1 = symbols('jx_1 jy_1 jz_1', integer=True)
jx_2, jy_2, jz_2 = symbols('jx_2 jy_2 jz_2', integer=True)

x_0 = a**4 + ix_0 * a**2
y_0 = a**4 + iy_0 * a**2
z_0 = a**4 + iz_0 * a**2

x_1 = ix_1 * a**3 + jx_1 * a**2
y_1 = iy_1 * a**3 + jy_1 * a**2
z_1 = iz_1 * a**3 + jz_1 * a**2

x_2 = ix_2 * a**3 + jx_2 * a**2
y_2 = iy_2 * a**3 + jy_2 * a**2
z_2 = iz_2 * a**3 + jz_2 * a**2

# Dictionary of X, Y, Z
X = {0: x_0, 1: x_1, 2: x_2}
Y = {0: y_0, 1: y_1, 2: y_2}
Z = {0: z_0, 1: z_1, 2: z_2}

def check_integrality_with_bounds(a, x, y, variable_bounds):
    """
    Check if the remainder is zero for all combinations of variable values within given bounds.
    
    Args:
    - a: The prime number (symbolic).
    - x, y: Expressions for the variables.
    - variable_bounds: A dictionary where keys are variables and values are (lower_bound, upper_bound).
    
    Returns:
    - True if the remainder is zero for any combination of variable values within bounds, False otherwise.
    """
    # Compute numerator and denominator
    numerator = simplify(a * (x + y))
    denominator = a + 1
    
    # Compute the quotient and remainder
    quotient, remainder = div(numerator, denominator)
    
    # Print for debugging
    print(f"Numerator: {numerator}")
    print(f"Denominator: {denominator}")
    print(f"Remainder: {remainder}")
    
    # Generate ranges for variables
    variable_ranges = {var: range(bounds[0], bounds[1] + 1) for var, bounds in variable_bounds.items()}
    
    # Iterate over all combinations of variable values
    from itertools import product
    for values in product(*variable_ranges.values()):
        substitutions = dict(zip(variable_ranges.keys(), values))
        remainder_value = remainder.subs(substitutions)
        
        # Check if remainder becomes zero
        if remainder_value == 0:
            print(f"Remainder is zero for: {substitutions}")
            return True  # Remainder is zero for this combination

    print("Remainder is not zero for any combination within the given bounds.")
    return False  # Remainder is not zero for all combinations

# Define bounds for variables
a_value = 11  # Replace with a prime number >= 7
variable_bounds = {
    ix_0: (1, a_value - 1),
    iy_0: (1, a_value - 1),
    ix_1: (1, int((a_value + 1)/2) - 1),
    iy_1: (1, int((a_value + 1)/2) - 1),
    ix_2: (int((a_value + 1)/2), a_value - 1),
    iy_2: (int((a_value + 1)/2), a_value - 1),
}

# Test for X[0] and Y[0]
result = check_integrality_with_bounds(a, X[0], Y[0], variable_bounds)
print(f"Result for X[0] and Y[0]: {result}")

"""
# Test for X[0] and Y[2]
result = check_integrality_with_bounds(a, X[0], Y[2], variable_bounds)
print(f"Result for X[0] and Y[2]: {result}")
"""