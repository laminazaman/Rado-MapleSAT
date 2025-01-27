
from pysat.solvers import Solver, Cadical195

# ax + ay = bz
class AAB:
    def generate_negative_indices(self, a, b, N):
        L = []
        for x in range(1, N+1):
            for y in range(x, N+1):
                lhs = a * (x+y)
                if (lhs%b == 0) and (lhs/b <= N):
                    L.append([x, y, int(lhs/b)])
        return L

    def generate_negative_clauses(self, a, b, N, k):
        indices = self.generate_negative_indices(a, b, N)
        clauses = []
        for i in range(len(indices)):
            I = indices[i]
            for j in range(k):        
                c = [ -((I[0]-1)*k+j+1), -((I[1]-1)*k+j+1), -((I[2]-1)*k+j+1)]
                clauses.append(c)
        return clauses

    def fixed_integers(self, color, L):
        clauses = []
        for i in range(len(L)):
            clauses.append([((L[i])-1)*k+color+1])
        return clauses

    def generate_exactly_one_color(self, N, k):
        clauses = []
        for i in range(1, N+1):
            c = [(i-1)*k+1, (i-1)*k+2, (i-1)*k+3]
            clauses.append(c)
            c = [-((i-1)*k+1), -((i-1)*k+2)]
            clauses.append(c)
            c = [-((i-1)*k+2), -((i-1)*k+3)]
            clauses.append(c)
            c = [-((i-1)*k+1), -((i-1)*k+3)]
            clauses.append(c)
        return clauses
    
    def get_colors(self, model, N, k):
        colors = []
        for i in range(1, N+1):
            L = [model[3*(i-1)], model[3*(i-1)+1], model[3*(i-1)+2]]
            for j in range(k):
                if L[j] > 0:
                    colors.append(j)
            i += 3
        return colors

import sys
n = int(sys.argv[1])
k = 3
a = int(sys.argv[2])
b = a+1

aab = AAB()
nc = aab.generate_negative_clauses(a, b, n, k)
ec = aab.generate_exactly_one_color(n, k)
C = nc
C.extend(ec)

def R_0(a): return [a * i + j + 1 for i in range((a - 5) // 2 + 1) for j in range((a - 5) // 2 + 1)]
def R_1(a): return [(a - 1) // 2 + a * i + j for i in range((a - 1) // 2 + 1) for j in range((a - 1) // 2 + 1)]
def R_2(a): return [a*(a + 1) // 2 + (a+3) // 2 + a * i + j for i in range(2) for j in range((a - 5) // 2 + 1)]
print(R_2(a))

def B_0(a): return [a*(a-3)//2 +a*i+j+1 for i in range(2) for j in range((a - 5) // 2 + 1)]
def B_1(a): return [((a + 1) * (a + 3)) // 2 + a + a * i + j for i in range((a - 5) // 2 + 1) for j in range((a - 5) // 2 + 1)]
def B_2(a): return [(a * (a + 1)) // 2 + 1 + a * i + j for i in range((a - 1) // 2 + 1) for j in range((a - 1) // 2 + 1)]
print(B_0(a))

def R(a): return R_0(a) + R_1(a) + R_2(a)
def R_L(a, N): return [i for i in range(N+1) if (i%(a*(a+1))) in R(a)]

rc = aab.fixed_integers(1, R_L(a, n))
C.extend(rc)

def B(a): return B_0(a) + B_1(a) + B_2(a)
def B_L(a, N): return [i for i in range(N+1) if (i%(a*(a+1))) in B(a)]

bc = aab.fixed_integers(2, B_L(a, n))
C.extend(bc)
import numpy as np
with Cadical195(use_timer = True) as s:
    for i in range(len(C)):
        s.add_clause(C[i])    
    
    result = s.solve()
    print(result)
    if result:
        model = s.get_model()
        print(model)
        colors = (aab.get_colors(model, n, k))
        print(colors)
        R = []
        B = []
        for j in range(len(colors)):
            if (j+1) % a**2 == 0:
                if colors[j] == 1:
                    R.append(j+1)
                elif colors[j] == 2:
                    B.append(j+1)
        R_ = np.array(R)/ a**2
        B_ = np.array(B)/ a**2
        print(f"R: {R_}")
        check = False
        for i in range(len(R_)-1):
            for j in range(len(R_)):
                if R_[i]+R_[j] % (a+1) == 0:
                    check = True
        print(f"check(R_): {check}")
        print(f"B: {B_}")

