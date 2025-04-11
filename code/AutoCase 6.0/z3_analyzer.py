import sympy as sp
import z3 as z3
import pprint
from z3_solver import Z3Solver

class Z3Analyzer:
    def __init__(self, vars = [], eq = [], assumptions = [], constraints = []):
        self.vars = vars
        self.eq = eq
        self.assumptions = assumptions
        self.constraints = constraints

    def get(self):
        return {
            'vars': self.vars,
            'eq': self.eq,
            'assumptions': self.assumptions,
            'constraints': self.constraints 
        }

    def all_but_one(self, index):
        partial = []
        for i in range(len(self.constraints)):
            if i == index: continue
            partial.append(self.constraints[i])
        return partial

    def analyze(self):
        result = {}
        s = Z3Solver(
            vars=self.vars, 
            constraints=[self.eq] + self.assumptions + self.constraints)
        print([self.eq] + self.assumptions + self.constraints)
        check = s.check()
        if check == z3.unsat:
            result['satisfiability'] = "UNSAT"
            """
            result['critical'] = []
            for i in range(len(self.constraints)):
                p = Z3Solver(vars=self.vars, constraints=[self.eq] + self.assumptions + self.all_but_one(i))
                pc = p.check()
                if pc == z3.sat:
                    result['critical'].append({
                        'constraint' : self.constraints[i],
                        'resulting_model': p.model()
                    })
            """
        elif check == z3.sat:
            result['satisfiability'] = "SAT"
            result['model'] = s.model()
        else:
            result['satisfiability'] = "UNKNOWN"
            result['model'] = None
        return result
    