import z3
import sympy as sp

class Z3Solver:
    def __init__(self, vars = [], constraints = []):
        self.vars = self.to_z3_vars(vars)  # {'a': Int('a'), 'b': Int('b'), ...}
        self.constraints = self.to_z3_constraints(constraints)
        self.solver = z3.Solver()
        self.solver.add(*self.constraints)

    def to_z3_vars(self, vars):
        z3_vars = {}
        for v in vars:
            z3_vars[str(v)] = z3.Int(str(v))
        return z3_vars

    def sp_to_z3_expr(self, expr, z3_vars):
        if isinstance(expr, sp.core.relational.Relational):
            lhs = self.sp_to_z3_expr(expr.lhs, z3_vars)
            rhs = self.sp_to_z3_expr(expr.rhs, z3_vars)
            op = expr.rel_op
            if op == '==': return lhs == rhs
            elif op == '!=': return lhs != rhs
            elif op == '>': return lhs > rhs
            elif op == '>=': return lhs >= rhs
            elif op == '<': return lhs < rhs
            elif op == '<=': return lhs <= rhs
            else: 
                raise NotImplementedError(f"Unknown rel_op: {op}")

        elif expr.is_Integer:
            return z3.IntVal(int(expr))

        elif expr.is_Add:
            return sum(self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args)

        elif expr.is_Mul:
            result = self.sp_to_z3_expr(expr.args[0], z3_vars)
            for arg in expr.args[1:]:
                result *= self.sp_to_z3_expr(arg, z3_vars)
            return result

        elif expr.is_Pow:
            base, exp = expr.args
            base_z3 = self.sp_to_z3_expr(base, z3_vars)
            exp_z3 = self.sp_to_z3_expr(exp, z3_vars)
            pow_expr = base_z3 ** exp_z3
            if pow_expr.sort_kind() != z3.Z3_INT_SORT:
                pow_expr = z3.ToInt(pow_expr)
            return pow_expr

        elif expr.func.__name__ == 'Mod':
            a, b = expr.args
            a_z3 = self.sp_to_z3_expr(a, z3_vars)
            b_z3 = self.sp_to_z3_expr(b, z3_vars)
            
            # Ensure both operands are of integer sort
            if not (z3.is_expr(a_z3) and a_z3.sort_kind() == z3.Z3_INT_SORT):
                raise ValueError(f"Z3 Mod: first argument not Int: {a} → {a_z3}")
            if not (z3.is_expr(b_z3) and b_z3.sort_kind() == z3.Z3_INT_SORT):
                raise ValueError(f"Z3 Mod: second argument not Int: {b} → {b_z3}")

            return a_z3 % b_z3
        
        elif isinstance(expr, (int, sp.Integer)):
            return z3.IntVal(int(expr))

        elif isinstance(expr, bool):
            return z3.BoolVal(expr)

        elif expr.is_number:
            return z3.IntVal(int(expr))

        elif isinstance(expr, sp.And):
            return z3.And(*[self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args])
        elif isinstance(expr, sp.Or):
            return z3.Or(*[self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args])
        elif isinstance(expr, sp.Not):
            return z3.Not(self.sp_to_z3_expr(expr.args[0], z3_vars))

        elif isinstance(expr, sp.Symbol):
            name = str(expr)
            if name in z3_vars:
                return z3_vars[name]
            else:
                # If the symbol is not found, add it to the Z3 variables list
                z3_vars[name] = z3.Int(name)
                return z3_vars[name]

        elif expr.is_Symbol:
            name = str(expr)
            if name in z3_vars:
                return z3_vars[name]
            else:
                raise ValueError(f"Symbol '{name}' not found in Z3 variables: {list(z3_vars.keys())}")

    @staticmethod
    def is_prime_z3(n):
        k = z3.Int('k')
        return z3.And(
            n > 1,
            z3.ForAll(k, z3.Implies(z3.And(k > 1, k < n), n % k != 0))
        )

    def to_z3_constraints(self, constraints):
        z3_constraints = []
        for c in constraints:
            if c in [True, False]:
                if c: continue  # True adds nothing
                else: z3_constraints.append(False)  # Unsatisfiable
                continue
            
            if isinstance(c, tuple) and c[0] == 'prime':
                var = c[1]
                if isinstance(var, sp.Symbol):
                    z3_var = self.vars[str(var)]
                    z3_constraints.append(self.is_prime_z3(z3_var))
                    continue
                else:
                    raise ValueError(f"Expected Symbol in ('prime', sym), got: {var}")

            try:
                z3_c = self.sp_to_z3_expr(c, self.vars) 
                if z3_c is None: raise ValueError(f"Expression converted to None: {c}")
                z3_constraints.append(z3_c)
            except Exception as e:
                raise ValueError(f"Failed to convert constraint: {c}\nError: {e}")

        return z3_constraints            

    def check(self):
        return self.solver.check()

    def model(self):
        if self.check() == z3.sat:
            return self.solver.model()
        return None
