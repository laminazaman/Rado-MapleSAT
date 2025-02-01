from sympy import symbols, diff, solve, simplify

# Define the variable and function
a = symbols('a', real=True)
f = a**3 - 3*a + 5  # Example function

# Compute the first derivative
f_prime = diff(f, a)
print("First Derivative:", f_prime)

critical_points = solve(f_prime, a)
print("Critical Points:", critical_points)



def partition_threshold(a):
    """
    Computes the threshold function T(i) for an a(a+1)-sized grid.
    
    Parameters:
        a (int): The size parameter for the partition.
        
    Returns:
        dict: A mapping of row index i to threshold T(i).
    """
    T = {}  # Dictionary to store the threshold values for each row i
    
    for i in range(1, a+1):
        T[i] = (a+1) - 2 * ((i-1) // 2)
    
    return T

from sympy import simplify

a, m_1, m_2, m_3, k_1, k_2, k_3, r_1, r_2, r_3 = symbols('a m_1 m_2 m_3 k_1 k_2 k_3 r_1 r_2 r_3', integers=True, positive=True)

x = m_1 * a * (a+1) + r_1
y = k_2 * a**2
z = m_3 * a * (a+1) + r_3

num = (a+1) * z - a * x
den = a**3
r = simplify(num/den)
print(r)


a = 7
C = {
    1 : [],
    2 : []
}
import math
for i in range(1, a+2):
    for j in range(1, a):
        if j > 2 * math.floor((i-1)/2.0):
            C[1].append(a*(i-1)+j)
        else:
            C[2].append(a*(i-1)+j)
print(C)