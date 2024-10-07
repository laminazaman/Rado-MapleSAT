# 10x + 10y = bz
a = 10
for b in range(11, 21):
    if b % 2 != 0 and b % 5 != 0:
        rado = a**3 * b // 2
        print(a, b, rado)

print("")

# 12x + 12y = bz
a = 12
for b in range(13, 21):
    if b % 2 != 0 and b % 3 != 0:
        rado = a**3 * b // 4
        print(a, b, rado)

print("")

# 14x + 14y = bz
a = 14
for b in range(15, 21):
    if b % 2 != 0 and b % 7 != 0:
        rado = a**3 * b // 2
        print(a, b, rado)

"""
# 4.3: R = a^3 * b
# Conditions: a is odd, 1 < a < b < 2a

for a in range(3, 16, 2):
    for b in range(a + 1, 2 * a):
        rado = a**3 * b
        print(a, b, rado)
    print("")
"""

"""
# ax + y = z
b = 1
for a in range(1, 31):
    rado = a**3 + 5 * a**2 + 7 * a + 1
    print(a, b, rado)

print("")

# ax + 2y = 2z
b = 2
for a in range(1, 31):
    if a % 2 != 0:
        rado = 9 * a**3 - 8 * a**2 + 103 * a + 8
        print(a, b, rado // 8)

print("")

# ax + 3y = 3z
b = 3
for a in range(4, 31):
    if a % 3 != 0:
        rado = a**3 + a**2 + 7 * a + 1
        print(a, b, rado)

print("")

# ax + 4y = 4z
b = 4
for a in range(7, 31):
    if a % 2 != 0:
        rado = a**3 + a**2 + 9 * a + 1
        print(a, b, rado)

print("")

# ax + 5y = 5z
b = 5
for a in range(7, 31):
    if a % 5 != 0:
        rado = a**3 + a**2 + 11 * a + 1
        print(a, b, rado)

print("")

# ax + 6y = 6z
b = 6
for a in range(11, 31):
    if a % 2 != 0 and a % 3 != 0:
        rado = a**3 + a**2 + 13 * a + 1
        print(a, b, rado)

print("")

# ax + 7y = 7z
b = 7
for a in range(11, 31):
    if a % 7 != 0:
        rado = a**3 + a**2 + 15 * a + 1
        print(a, b, rado)

print("")

# ax + 8y = 8z
b = 8
for a in range(13, 31):
    if a % 2 != 0:
        rado = a**3 + a**2 + 17 * a + 1
        print(a, b, rado)

print("")

# ax + 9y = 9z
b = 9
for a in range(14, 31):
    if a % 3 != 0:
        rado = a**3 + a**2 + 19 * a + 1
        print(a, b, rado)

print("")

# ax + 10y = 10z
b = 10
for a in range(17, 31):
    if a % 2 != 0 and a % 5 != 0:
        rado = a**3 + a**2 + 21 * a + 1
        print(a, b, rado)

print("")

# ax + 11y = 11z
b = 11
for a in range(17, 31):
    if a % 11 != 0:
        rado = a**3 + a**2 + 23 * a + 1
        print(a, b, rado)

print("")

# ax + 12y = 12z
b = 12
for a in range(19, 31):
    if a % 2 != 0 and a % 3 != 0:
        rado = a**3 + a**2 + 25 * a + 1
        print(a, b, rado)

print("")

# ax + 13y = 13z
b = 13
for a in range(20, 31):
    if a % 13 != 0:
        rado = a**3 + a**2 + 27 * a + 1
        print(a, b, rado)

print("")

# ax + 14y = 14z
b = 14
for a in range(23, 31):
    if a % 2 != 0 and a % 7 != 0:
        rado = a**3 + a**2 + 29 * a + 1
        print(a, b, rado)

print("")

# ax + 15y = 15z
b = 15
for a in range(26, 31):
    if a % 3 != 0 and a % 5 != 0:
        rado = a**3 + a**2 + 31 * a + 1
        print(a, b, rado)
"""