# ax + y = z
for a in range(1, 21):
    rado = a**3 + 5 * a**2 + 7 * a + 1
    print(rado)

print("")

# ax + 2y = 2z
for a in range(1, 11, 2):
    rado = 9 * a**3 - 8 * a**2 + 103 * a + 8
    print(rado // 8)

print("")

# ax + 3y = 3z
for a in range(4, 11):
    if a % 3 != 0:
        rado = a**3 + a**2 + 7 * a + 1
        print(rado)

"""
4       3       3       109

5       3       3       186

7       3       3       442

8       3       3       633

10      3       3       1171
"""

print("")

# ax + 4y = 4z
for a in range(7, 31):
    if a % 2 == 1:
        rado = a**3 + a**2 + 9 * a + 1
        print(rado)

"""
7       4       4       456

9       4       4       892

11      4       4       1552

13      4       4       2484

15      4       4       3736

17      4       4       5356

19      4       4       7392

21      4       4       9892

23      4       4       12904

25      4       4       16476

27      4       4       20656

29      4       4       25492
"""