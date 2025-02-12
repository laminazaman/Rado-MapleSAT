### **Documentation on AutoCase**

## **1. Introduction**
AutoCase is an automated case prover designed for handling **symbolic interval arithmetic, divisibility constraints, and modular proof generation** in mathematical and combinatorial structures. It utilizes **SymPy** for symbolic computations and implements a structured approach to generating and verifying cases based on interval properties and colour-based partitioning.

---

## **2. Core Components**
AutoCase consists of the following major components:

1. **`colour_case_prover.py`** - Manages interval partitions, colour assignments, proof generation, and case checking.
2. **`interval.py`** - Handles symbolic interval definitions, constraints, and divisibility conditions.
3. **`divisibility.py`** - Implements divisibility logic, ensuring valid number properties in intervals.
4. **`divitems.py`** - Defines `DivItems`, a class to track required and forbidden divisibility constraints.
5. **Example Files** (`example.a.1.1.py` and `example.a.1.1.proof.txt`) - Demonstrate how AutoCase applies its logic to specific cases.

---

## **3. `colour_case_prover.py` - Colour-Based Proof Generation**
This module is responsible for:
- **Storing interval data** and associated properties.
- **Assigning colours** to different intervals.
- **Defining and solving mathematical equations**.
- **Generating feasible colour-based cases**.
- **Generating proof statements** by analyzing divisibility and interval conditions.

### **Key Functions**
#### **Initialization**
```python
class ColorCaseProver:
    def __init__(self):
        self.intervals = dict()
        self.colouring = dict()
        self.equation = list()
        self.substitution = {}
        self.divisibility = Divisibility({})
        self.statement = ""
```
- `intervals`: Stores named interval objects.
- `colouring`: Maps interval names to colour categories.
- `equation`: Stores the primary equation to be solved.
- `substitution`: Tracks symbolic substitutions.

#### **Interval & Colour Management**
```python
def add_interval(self, name, interval):
    self.intervals[name] = interval

def add_intervals_to_colour(self, c, names):
    for name in names:
        self.add_interval_to_colour(c, name)
```
- Assigns named **interval objects**.
- Groups intervals under **colour categories**.

#### **Equation & Proof Generation**
```python
def generate_cases(self):
    colours = list(self.colouring.keys())
    cases = {colours[i]: self.generate_colour_cases(colours[i]) for i in range(len(colours))}
    return cases

def generate_proof(self, colour_cases):
    output = dict()
    output_verified = True
    for colour_case in colour_cases:
        output[colour_case] = []
        for case in colour_cases[colour_case]:
            lhs_intervals = case[0]
            z_min_array = [self.intervals[lhs_intervals[i]].get_min() * self.equation[i] for i in range(len(lhs_intervals))]
            z_min = sp.simplify(sp.Add(*z_min_array) / self.equation[-1])

            z_max_array = [self.intervals[lhs_intervals[i]].get_max() * self.equation[i] for i in range(len(lhs_intervals))]
            z_max = sp.simplify(sp.Add(*z_max_array) / self.equation[-1])
```
- `generate_cases()`: Produces structured cases based on colour categories.
- `generate_proof()`: Checks interval containment and divisibility constraints, ensuring contradictions.

---

## **4. `interval.py` - Symbolic Interval Representation**
This module defines **interval objects** that store:
- **Symbolic bounds** using `sympy.Interval`.
- **Divisibility properties** (e.g., multiples of \( a^2 \) but not \( a^3 \)).
- **Membership checking** for symbolic values.

### **Key Functions**
#### **Interval Initialization**
```python
class Interval:
    def __init__(self, symbols, interval, divitems, subs):
        self.interval = interval
        self.divitems = divitems
        self.symbols = symbols
        self.subs = subs
        self.min, self.max = self.get_min_max()
```
- Defines an **interval with divisibility conditions**.
- **Computes min/max values** while respecting constraints.

#### **Membership Checking**
```python
def contains(self, z):
    in_range = sp.And(
        sp.Not(self.below_the_lower_bound(z)), 
        sp.Not(self.above_the_upper_bound(z))
    )

    div_conditions = [sp.Mod(z, d) == 0 for d in self.get_divitems()]
    nondiv_conditions = [sp.Mod(z, n) != 0 for n in self.get_divitems()]

    return sp.simplify(sp.And(in_range, *div_conditions, *nondiv_conditions))
```
- **Ensures \( z \) is inside the interval**.
- **Checks required divisibility constraints**.

---

## **5. `divisibility.py` - Handling Divisibility Conditions**
This module ensures values **satisfy required or forbidden divisibility**.

### **Key Functions**
#### **Check If Expression is Integral**
```python
def rhs_is_integral(self, exp, divitems=[]):
    texp = sp.simplify(exp)
    if texp.is_integer:
        return True
    else:
        for item in divitems:
            if item[1]:  # Must be divisible
                texp *= item[0]
                if texp.is_integer:
                    return True
        return False
```
- Ensures expressions are **integer values** when needed.

#### **Validate Modulo Constraints**
```python
def satisfies(self, exp, divitems=[]):
    for item in divitems:
        r = sp.simplify(sp.Mod(exp, item[0]))
        if item[1] and r != 0:
            return False, item
        elif not item[1] and r == 0:
            return False, item
    return True, None
```
- **Confirms valid divisibility properties** for interval members.

---

## **6. `divitems.py` - Storing Divisibility Constraints**
Defines **divisibility rules** to check for:
- **Must be divisible by** \( n \).
- **Must NOT be divisible by** \( n \).

### **Example**
```python
class DivItems:
    def __init__(self, divitems=None):
        self.divitems = [DivItem(item[0], item[1]) for item in divitems] if divitems else []

    def add(self, divitem):
        self.divitems.append(DivItem(divitem[0], divitem[1]))

    def get(self):
        return [item.get() for item in self.divitems]
```
- `DivItem(exp, divides)`: Represents divisibility conditions.

---

## **7. Example: Applying AutoCase**
### **Running `example.a.1.1.py`**
This script:
1. **Defines symbolic intervals \( P_0, P_1, \dots, P_6 \)**.
2. **Assigns them to sets \( D1, D2, R1, B1, \dots \)**.
3. **Initializes the prover** and assigns **colour categories**.
4. **Generates and verifies cases** for an equation.

### **Example Output**
```
Example: For a ≥ 1, R_3(E(3, 0; a, 1, 1)) ≥ a^3+5a^2+7a+1.

All cases led to contradiction?: True
```
This confirms that **AutoCase successfully verifies the statement**.

---

## **8. Conclusion**
AutoCase is a powerful framework for:
✔ **Symbolic interval arithmetic**.  
✔ **Divisibility-based filtering**.  
✔ **Case-by-case proof verification**.  
✔ **Handling modular constraints using SymPy**.  
