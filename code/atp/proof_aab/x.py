# Importing necessary libraries
import pandas as pd

# Define constants
a = 7  # Given a = 7

# Define ranges for variables
m_1_range = range(0, a**2)  # 0 <= m_1 < a^2
m_3_range = range(0, a**2)  # 0 <= m_3 < a^2
r_1_range = range(1, a * (a + 1))  # 0 < r_1 < a(a+1)
r_3_range = range(1, a * (a + 1))  # 0 < r_3 < a(a+1)

# Define the remainder expression
def compute_remainder(m_1, m_3, r_1, r_3, a):
    return -a**2 * m_1 + 2 * a**2 * m_3 + a * m_3 - a * r_1 + a * r_3 + r_3

# Collect results in a DataFrame-friendly structure
results = []

for m_1 in m_1_range:
    for m_3 in m_3_range:
        for r_1 in r_1_range:
            for r_3 in r_3_range:
                remainder = compute_remainder(m_1, m_3, r_1, r_3, a)
                divisible_by_a3 = remainder % a**3 == 0
                results.append({
                    "m_1": m_1,
                    "m_3": m_3,
                    "r_1": r_1,
                    "r_3": r_3,
                    "Remainder": remainder,
                    "Divisible by a^3": divisible_by_a3
                })
                if remainder == 0:
                    x = a*m_1*(a+1)+r_1
                    z = a*m_3*(a+1)+r_3
                    if (x%a==0 or z%a==0):
                        continue
                    print(f"{m_1}.{m_3}.{r_1}.{r_3}.{x}.{z}.GOTCHA!")
                    exit(0)

# Convert results to a DataFrame and display
df_results = pd.DataFrame(results)
print(df_results)
