import sympy as sp

import pprint
from divitems import DivItems
from interval import Interval
from divisibility import Divisibility
from colour_case_prover import ColorCaseProver

# Define variables
a = sp.symbols('a', integer=True, positive=True)

substitution = {a : 7}

# Define as a Sympy interval
P = sp.Interval(1, a**3 * (a + 1)-1)
# Define the filtered sets as custom-defined intervals
A_0 = Interval([a], P, DivItems([(a, True), (a**2, False)]), substitution)
ccp = ColorCaseProver()
ccp.set_statement("Lemma: Let a be a positive integer and X = A_0(a). Then the set X contains no solution to E(3, 0; a, a, a+ 1).")
ccp.add_interval("A_0", A_0)
ccp.set_equation([1, 1, (1+1/a)])
ccp.set_substitution(substitution)
ccp.add_intervals_to_colour(0, ["A_0"])
cases = ccp.generate_cases()
ccp.generate_proof(cases)
