from sympy import Eq, simplify, div, solve
from itertools import product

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

def check_integrality_with_dependent_bounds(a, x, y, a_value):
    """
    Check if the remainder is zero for all combinations of variable values within given bounds.
    Handles dependent bounds for variables like jx_1, jy_1.
    
    Args:
    - a: The prime number (symbolic).
    - x, y: Expressions for the variables.
    - a_value: Numerical value of `a` (must be prime and >= 7).
    
    Returns:
    - True if the remainder is zero for any combination of variable values within bounds, False otherwise.
    """
    # Bounds for variables
    variable_bounds = {
        ix_0: (1, a_value - 1),
        iy_0: (1, a_value - 1),
        ix_1: (1, int((a_value + 1) / 2) - 1),
        iy_1: (1, int((a_value + 1) / 2) - 1),
        ix_2: (int((a_value + 1) / 2), a_value - 1),
        iy_2: (int((a_value + 1) / 2), a_value - 1),
    }

    # Compute numerator and denominator
    numerator = simplify(a * (x + y))
    denominator = a + 1

    # Compute the quotient and remainder
    quotient, remainder = div(numerator, denominator)

    # Print for debugging
    print(f"Numerator: {numerator}")
    print(f"Denominator: {denominator}")
    print(f"Quotient: {quotient}")
    print(f"Remainder: {remainder}")

    """
    # Iterate over ix_0, iy_0, ix_1, iy_1, ix_2, iy_2
    for ix_0_val, iy_0_val, ix_1_val, iy_1_val, ix_2_val, iy_2_val in product(
        range(*variable_bounds[ix_0]),
        range(*variable_bounds[iy_0]),
        range(*variable_bounds[ix_1]),
        range(*variable_bounds[iy_1]),
        range(*variable_bounds[ix_2]),
        range(*variable_bounds[iy_2]),
    ):
        # Dependent bounds for jx_1, jy_1 and jx_2, jy_2
        for jx_1_val, jy_1_val in product(
            range(1, ix_1_val),  # 1 <= jx_1, jy_1 <= ix_1 - 1
            range(1, iy_1_val),
        ):
            for jx_2_val, jy_2_val in product(
                range(1, ix_2_val + 1),  # 1 <= jx_2, jy_2 <= ix_2
                range(1, iy_2_val + 1),
            ):
                # Substitutions for all variables
                substitutions = {
                    ix_0: ix_0_val, iy_0: iy_0_val,
                    ix_1: ix_1_val, iy_1: iy_1_val,
                    ix_2: ix_2_val, iy_2: iy_2_val,
                    jx_1: jx_1_val, jy_1: jy_1_val,
                    jx_2: jx_2_val, jy_2: jy_2_val,
                }

                # Evaluate the remainder
                remainder_value = remainder.subs(substitutions)

                # Check if remainder becomes zero
                if remainder_value == 0:
                    quotient_value = quotient.subs(substitutions)
                    print(f"Remainder is zero for: {substitutions}")
                    print(f"Qutient is: {quotient_value}")
                    return True  # Remainder is zero for this combination

    print("Remainder is not zero for any combination within the given bounds.")
    return False  # Remainder is not zero for all combinations
    """

# Example usage with prime a = 7
for i in range(3):
    for j in range(3):
        result = check_integrality_with_dependent_bounds(a, X[i], Y[j], a_value=7)
        print(f"Result for X[{i}] and Y[{j}]: {result}")



