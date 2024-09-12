import sympy as sp

class FormulaGenerator:
    def __init__(self, polynomials, solutions, n_colors):
        self.polynomials = polynomials
        self.solutions = solutions
        self.n_colors = n_colors
        self.clauses = []

    def generate_symbolic_formula(self):
        # Define symbolic variables
        self.variables = {}
        for i in range(len(self.polynomials)):
            self.variables[i] = []
            for j in range(self.n_colors):
                self.variables[i].append(sp.symbols(f'v_{i}_{j}')) 

        # Add clauses: at least one colour assigned to a polynomial
        for i in range(len(self.polynomials)):
            clause = []
            for j in range(self.n_colors):
                clause.append(self.variables[i][j])
            self.clauses.append(clause)

        # Add clauses: at most one colour assigned to a polynomial
        for i in range(len(self.polynomials)):
            for j in range(self.n_colors):
                for k in range(j+1, self.n_colors):
                    clause = [-self.variables[i][j], -self.variables[i][k]]
                    self.clauses.append(clause)        

        # Add clasues: prevent monochromatic solutions to ax+y=z
        for i in range(len(self.solutions)):
            for j in range(self.n_colors):
                clause = []
                for k in range(len(self.solutions[i])):
                    poly_index = self.solutions[i][k]
                    clause.append(-self.variables[poly_index][j])
                self.clauses.append(clause)

    def generate_numeric_formula(self):
        new_clauses = []
        for i in range(len(self.clauses)):
            clause = self.clauses[i]
            new_clause = []
            for j in range(len(clause)):
                v = str(clause[j])
                if v.startswith('-'): 
                    sign = -1
                else:
                    sign = 1
                parts = v.split("_")
                vi = int(parts[1])
                vj = int(parts[2])
                new_clause.append(sign*(vi*self.n_colors+vj+1))
            new_clauses.append(new_clause)
        return new_clauses


