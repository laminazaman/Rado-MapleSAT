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
    ################################################################
    @staticmethod
    def extract_all_symbols(constraints):
        from sympy import preorder_traversal, Symbol
        symbols = set()
        for c in constraints:
            if isinstance(c, tuple):
                args = c[1:]  # skip the tag
            else:
                args = [c]
            for expr in args:
                if hasattr(expr, 'free_symbols'):
                    symbols |= expr.free_symbols
                elif isinstance(expr, Symbol):
                    symbols.add(expr)
        return list(symbols)


    @staticmethod
    def is_prime_z3(n):
        k = z3.Int('k')
        return z3.And(
            n > 1,
            z3.Not(z3.Exists(k, z3.And(k > 1, k < n, n % k == 0)))
        )

    def gcd_multi_z3(self, args):
        g = z3.Int(f"gcd_{'_'.join(str(arg) for arg in args)}")
        t = z3.Int("t_gcd_check")

        divisibility = z3.And(*[(arg % g == 0) for arg in args])
        maximality = z3.ForAll(t, z3.Implies(
            z3.And(t > 0, *[(arg % t == 0) for arg in args]),
            t <= g
        ))

        return z3.Exists(g, z3.And(g > 0, divisibility, maximality))

    def lcm_multi_z3(self, args):
        x = z3.Int(f"lcm_{'_'.join(str(arg) for arg in args)}")
        t = z3.Int("t_lcm_test")

        divisible_by_all = z3.And(*[(x % arg == 0) for arg in args])
        minimality = z3.ForAll(t, z3.Implies(
            z3.And(t > 0, *[(t % arg == 0) for arg in args]),
            x <= t
        ))

        return z3.Exists(x, z3.And(x > 0, divisible_by_all, minimality))

    def cross_multiply_constraint(self, expr):
        if isinstance(expr, sp.Rel):
            lhs = sp.together(expr.lhs)
            rhs = sp.together(expr.rhs)

            lhs_num, lhs_den = sp.fraction(lhs)
            rhs_num, rhs_den = sp.fraction(rhs)

            lhs_expr = lhs_num * rhs_den
            rhs_expr = rhs_num * lhs_den
            return expr.func(lhs_expr, rhs_expr)
        
        return expr
    ################################################################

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
        elif isinstance(expr, (int, sp.Integer)): return z3.IntVal(int(expr))
        elif isinstance(expr, (float, sp.Float)): return z3.RealVal(float(expr))
        elif isinstance(expr, (bool)) or expr == sp.true or expr == sp.false: return z3.BoolVal(bool(expr))
        elif isinstance(expr, sp.Add): return sum(self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args) 
        elif isinstance(expr, sp.And): return z3.And(*[self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args])
        elif isinstance(expr, sp.Or): return z3.Or(*[self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args])
        elif isinstance(expr, sp.Not): return z3.Not(self.sp_to_z3_expr(expr.args[0], z3_vars))
        elif isinstance(expr, sp.Mul):
            result = self.sp_to_z3_expr(expr.args[0], z3_vars)
            for arg in expr.args[1:]:
                result *= self.sp_to_z3_expr(arg, z3_vars)
            return result
        elif isinstance(expr, sp.Pow):
            base, exp = expr.args
            base_z3 = self.sp_to_z3_expr(base, z3_vars)
            exp_z3 = self.sp_to_z3_expr(exp, z3_vars)
            pow_expr = base_z3 ** exp_z3
            if pow_expr.sort_kind() != z3.Z3_INT_SORT:
                pow_expr = z3.ToInt(pow_expr)
            return pow_expr
        elif hasattr(expr, "func") and expr.func.__name__ == 'Mod':
            a, b = expr.args
            a_z3 = self.sp_to_z3_expr(a, z3_vars)
            b_z3 = self.sp_to_z3_expr(b, z3_vars)
            
            if not (z3.is_expr(a_z3) and a_z3.sort_kind() == z3.Z3_INT_SORT):
                raise ValueError(f"Z3 Mod: first argument not Int: {a} → {a_z3}")
            if not (z3.is_expr(b_z3) and b_z3.sort_kind() == z3.Z3_INT_SORT):
                raise ValueError(f"Z3 Mod: second argument not Int: {b} → {b_z3}")
            return a_z3 % b_z3
        elif hasattr(expr, "func") and expr.func.__name__ == 'gcd':
            args_z3 = [self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args]
            return self.gcd_multi_z3(args_z3)
        elif hasattr(expr, "func") and expr.func.__name__ == 'lcm':
            args_z3 = [self.sp_to_z3_expr(arg, z3_vars) for arg in expr.args]
            return self.lcm_multi_z3(args_z3)
        elif isinstance(expr, sp.Symbol):
            name = str(expr)
            return z3_vars.get(name, z3.Int(name))


    def to_z3_constraints(self, constraints):
        z3_constraints = []
        for c in constraints:
            if c in [True, False]:
                if c: continue  # True adds nothing
                else: z3_constraints.append(False)  # Unsatisfiable
                continue

            if isinstance(c, tuple):
                tag = c[0]
                args = c[1:]

                if tag == 'prime':
                    var = args[0]
                    z3_var = self.vars[str(var)]
                    z3_constraints.append(self.is_prime_z3(z3_var))
                    print(z3_constraints)
                    continue

                elif tag == 'odd':
                    var = args[0]
                    z3_var = self.vars[str(var)]
                    z3_constraints.append(z3_var % 2 == 1)
                    continue

                elif tag == 'even':
                    var = args[0]
                    z3_var = self.vars[str(var)]
                    z3_constraints.append(z3_var % 2 == 0)
                    continue

                elif tag == 'divides':
                    d, n = args
                    d_z3 = self.vars[str(d)]
                    n_z3 = self.vars[str(n)]
                    z3_constraints.append(n_z3 % d_z3 == 0)
                    continue

                elif tag == 'coprime':
                    a, b = args
                    a_z3 = self.vars[str(a)]
                    b_z3 = self.vars[str(b)]
                    z3_constraints.append(self.gcd_multi_z3([a_z3, b_z3]) == 1)
                    continue

            try:
                c = sp.expand(self.cross_multiply_constraint(c))
                z3_c = self.sp_to_z3_expr(c, self.vars) 
                if z3_c is None: raise ValueError(f"Expression converted to None: {c}")
                z3_constraints.append(z3_c)
            except Exception as e:
                raise ValueError(f"Failed to convert constraint: {c}\nError: {e}")

        return z3_constraints            
    ################################################################

    def check(self):
        return self.solver.check()

    def model(self):
        if self.check() == z3.sat:
            return self.solver.model()
        return None
