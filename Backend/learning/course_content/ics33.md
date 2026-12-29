# Modules and Namespaces

## Prerequisite Bridge: Read This First

Review assignment, function calls, lists, dictionaries, classes, exceptions, modules, and loops before proceeding. Assignment binds names to objects; each call creates local state; Python protocols connect syntax to methods.

### Check your Python environment

A Python project consists of source files, the interpreter that executes them, and any dependencies it needs. A virtual environment isolates dependencies for one project.

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip --version
python -m unittest discover
```

Run statements in a REPL to isolate a question about behavior; put reusable definitions in files. Use `help(type)`, `dir(object)` and the official documentation to discover operations. The interactive prompt is not part of the Python code.

## Name Lookup and Scope

### Learning goals

- Locate a name using Local, Enclosing, Global, and Built-in scopes.
- Distinguish rebinding from mutating a shared object.
- Explain when `nonlocal` or `global` changes lookup behavior.

### Key ideas

A **name** is not a box that permanently contains a value. It is a binding inside a **namespace**, which is a mapping from names to objects. Assignment creates or replaces a binding. Two names may refer to the same mutable object, so changing that object can be visible through both names.

Python usually resolves an unqualified name with the **LEGB rule**:

1. **Local** — names created in the current function call.
2. **Enclosing** — names in surrounding function calls.
3. **Global** — names in the current module.
4. **Built-in** — names such as `len`, `list`, and `print`.

A useful way to study a Python feature is to ask three questions: How does it work? What is it meant to achieve? How can our own code influence it? Name lookup is a good example. We first trace where Python searches, then use local scope to keep implementation details separate, and finally use `global` or `nonlocal` only when rebinding an outer name is genuinely part of the design.

A function gets a fresh local namespace on every call. Assigning to a name anywhere in a function normally makes that name local throughout that function. Reading it before the assignment therefore raises `UnboundLocalError`; Python does not fall back to a global name with the same spelling. `nonlocal` selects a binding in an enclosing function. `global` selects a binding in the module.

### Examples

```python
rate = 3

def make_quote(quantity):
    rate = 5
    return quantity * rate

print(make_quote(4))
print(rate)
```

```text
20
3
```

**How it works.** The call creates a local `rate` binding whose value is 5. It shadows, but does not modify, the module-level `rate`.

```python
def make_counter():
    count = 0

    def next_count():
        nonlocal count
        count += 1
        return count

    return next_count

counter = make_counter()
print(counter(), counter(), counter())
```

```text
1 2 3
```

**How it works.** Each call to `next_count()` rebinds `count` in the enclosing `make_counter()` scope. That enclosing binding survives because the returned function closes over it.

### Inspect namespaces directly

- `globals()` returns the current module's namespace; `locals()` describes names in the current scope. At module level they refer to the same namespace. Do not rely on modifying the dictionary returned by `locals()` inside a function.
- `__builtins__` is an implementation detail; the `builtins` module gives explicit access to built-in names.
- A scope is the region where a binding can be referenced without qualifying its name. A namespace is the actual association between names and objects.

```python
import builtins

size = 99

def measure(values):
    size = len(values)               # local binding, not the global size
    return locals()["size"]

assert measure([8, 6]) == 2
assert globals()["size"] == 99

len = 42                            # shadows the built-in name
assert builtins.len("abc") == 3
del len                             # removes shadowing binding
assert len("abc") == 3
```

### Assignment changes how a function resolves a name

```python
credits = 10

def broken():
    print(credits)                  # UnboundLocalError: local name not yet bound
    credits = 20                    # assignment makes credits local throughout

def update():
    global credits                  # write the module binding, not a new local
    credits += 2

update()
assert credits == 12
```

Calling `broken()` fails before reaching the assignment. By contrast, mutating a global list with `append` needs no `global` declaration because no name is rebound. A nested function can capture a variable from an enclosing scope; use `nonlocal` to replace that enclosing binding. Each invocation of a closure factory creates its own captured state.

## Imports and Module Loading

### Learning goals

- Trace what Python does during the first import.
- Compare importing a module with importing one name.
- Use a main guard to separate reusable definitions from application startup.

### Key ideas

A **module** is an object, usually created from a Python file. Its global namespace is stored as module attributes. `import math` binds one module object to the name `math`; `from math import sqrt` binds the selected object directly to the name `sqrt`. The first form preserves where the name came from and usually makes large programs easier to read.

On an import, Python searches for the module, creates its module object, executes its top-level code, and caches the object in `sys.modules`. A later ordinary import reuses the cached module rather than executing the file again. That explains why import-time side effects usually happen once per process.

Every module has a `__name__`. When a file is executed as the program’s entry point, its `__name__` is `"__main__"`. When imported, `__name__` is the module’s import name. A **main guard** keeps demonstrations and command-line behavior from running during import.

Avoid wildcard imports because they hide a name’s origin and can replace existing bindings. Imports at the top of a file make dependencies visible. Circular imports usually signal that responsibilities should be reorganized into a third module or that an import should be moved behind a function boundary with care.

### Example

Create two files named prices.py and receipt.py in the same folder. Run receipt.py, not prices.py, to see the output below.

```python
# prices.py
TAX_RATE = 0.08

def total(subtotal):
    return subtotal * (1 + TAX_RATE)

if __name__ == "__main__":
    print(total(10))
```

```python
# receipt.py
import prices

print(round(prices.total(25), 2))
```

```text
27.0
```

**How it works.** Importing `prices` executes its definitions and binds the module object in `receipt.py`. The guarded demonstration does not run because `prices.__name__` is `"prices"`, not `"__main__"`.

### Loading once versus binding repeatedly

Create these two files in the same directory.

```python
# meter.py
print("loading meter")
level = 4

def raise_level():
    global level
    level += 1
```

```python
# app.py
import meter as m
from meter import level
import sys

m.raise_level()
print(m.level, level)               # 5 4: imported int binding did not update
assert sys.modules["meter"] is m

def report():
    import meter                    # local module binding
    return meter.level

assert report() == 5                # module body did not run again
```

Expected output when app.py runs: `loading meter` and then `5 4`. Importing a module inside a function places a binding in that function, not in the caller's global namespace. A file is usually loaded once per interpreter under its import name, whereas the import statement may run many times.

Use `import package.module` and qualified attributes for clarity. `from package import name as alias` selects one binding. Import resolution uses the module cache and search machinery, including locations in `sys.path`; naming a local file `random.py` may unintentionally shadow a standard-library module.

## Quick Review: Common Traps

### Objects and names

**Use.** Think of assignment as attaching a name to an object, especially when lists or dictionaries are shared.

**Difference.** Rebinding a name changes that one binding. Mutating an object changes the object seen through every alias.

```python
first = [1, 2]
second = first
# Mutate the existing list by adding one item.
first.append(3)
first = [9]
print(first, second)
```

```text
[9] [1, 2, 3]
```

### Importing a module and importing a name

**Use.** Prefer `import statistics` when origin and namespace clarity matter.

**Difference.** `import statistics` binds a module. `from statistics import mean` binds the function directly.

```python
import statistics
from statistics import mean

print(statistics.mean([2, 4]), mean([2, 4]))
```

```text
3 3
```

# Objects, Function Parameters, and Context Managers

## Classes and Objects

### Learning goals

- Distinguish an instance namespace from a class namespace.
- Trace attribute lookup and bound-method creation.
- Place mutable per-instance state in `__init__`.

### Key ideas

A class defines a new kind of object: the state its instances can store and the operations they support. An instance usually stores attributes in an instance namespace exposed by `__dict__`. The class is also an object with its own namespace. Methods are class attributes whose values are functions.

When `account.deposit(5)` is evaluated, Python finds `deposit` through the instance’s class and creates a **bound method** that supplies `account` as the first argument. This is why the first parameter is conventionally named `self`. It is not a keyword; it is an ordinary parameter receiving the instance.

Attribute lookup first checks the instance, then its class and base classes. Assigning `instance.name = value` normally creates or replaces an instance attribute. Assigning `Class.name = value` changes the class attribute. Per-instance mutable state belongs in `__init__`, because a mutable class attribute would be shared.

Methods and ordinary attributes participate in the same lookup machinery. An `AttributeError` for a missing method is evidence of that unity: Python looked for an attribute whose value could be called and did not find one.

### Example

```python
# Define a new type named StudyGroup.
class StudyGroup:
    school = "UCI"

    def __init__(self, name):
        self.name = name
        self.members = []

    def add(self, member):
        self.members.append(member)

first = StudyGroup("Python")
second = StudyGroup("Databases")
first.add("Mina")

print(first.__dict__)
print(second.__dict__)
print(first.school, second.school)
```

```text
{'name': 'Python', 'members': ['Mina']}
{'name': 'Databases', 'members': []}
UCI UCI
```

**How it works.** Each object receives its own `members` list in `__init__`. The string `school` is read from the class because neither instance shadows it.

### Instance dictionaries, class dictionaries and bound methods

```python
class Ticket:
    service_fee = 2

    def __init__(self, cost):
        self.cost = cost

    def total(self):
        return self.cost + self.service_fee

a = Ticket(10)
b = Ticket(20)
assert vars(a) == {"cost": 10}
assert Ticket.total(a) == a.total() == 12
a.service_fee = 5                   # shadows class attribute on a only
assert a.total() == 15
assert b.total() == 22
Ticket.service_fee = 3              # b still looks up fee on the class
assert b.total() == 23
del a.service_fee
assert a.total() == 13
```

When an ordinary method is accessed via an instance, Python supplies the instance as its first argument. The class stores the function; each instance need not store a copy. Ordinary attribute lookup commonly checks instance state and the class hierarchy (data descriptors such as properties take precedence over the instance dictionary).

### Class method versus static method

```python
class Distance:
    def __init__(self, meters):
        self.meters = meters

    @classmethod
    def from_km(cls, kilometers):
        return cls(kilometers * 1000)   # constructs the class actually called

    @staticmethod
    def valid(meters):
        return meters >= 0             # needs neither instance nor class state

class RaceDistance(Distance):
    pass

assert isinstance(RaceDistance.from_km(5), RaceDistance)
assert Distance.valid(12)
```

A class method receives the class automatically, which makes it appropriate for alternative constructors. A static method receives neither implicit argument. Shared mutable class attributes are shared by all instances unless deliberately replaced; per-instance lists belong in `__init__`.

## Function Parameters

### Learning goals

- Bind positional and keyword arguments to parameters.
- Use unpacking only when it clarifies a call.
- Avoid shared mutable default arguments.

### Key ideas

**Arguments** appear in a call; **parameters** appear in a definition. Positional arguments bind by order. Keyword arguments bind by parameter name. Positional arguments must precede keyword arguments in a call.

Python supports flexible interfaces:

- `*items` in a call unpacks an iterable into positional arguments.
- `**options` in a call unpacks a mapping into keyword arguments.
- `*args` in a definition packs extra positional arguments into a tuple.
- `**kwargs` packs extra keyword arguments into a dictionary.
- Parameters after `*` are **keyword-only**.
- Parameters before `/` are **positional-only**.

Default values are evaluated once when the `def` statement runs, not every time the function is called. A mutable default can therefore retain changes across calls. Use `None` as a sentinel and create a fresh list inside the function.

Flexible parameters should clarify a design, not merely demonstrate syntax. Keyword-only parameters are valuable when a bare value would be mysterious at the call site.

### Examples

```python
def describe(course, units=4, *, online=False):
    mode = "online" if online else "in person"
    return f"{course}: {units} units, {mode}"

options = {"units": 4, "online": True}
print(describe("ICS 33", **options))
```

```text
ICS 33: 4 units, online
```

**How it works.** Dictionary unpacking matches the keys to parameter names. `online` must be named because it follows `*`.

```python
def collect(value, results=None):
    if results is None:
        results = []
    # Mutate the existing list by adding one item.
    results.append(value)
    return results

print(collect("A"))
print(collect("B"))
```

```text
['A']
['B']
```

**How it works.** Each omitted `results` argument creates a new list, so the calls do not share hidden state.

### All five parameter kinds in one function

```python
def record(student, /, score=0, *tags, active=True, **details):
    return student, score, tags, active, details

result = record("Maya", 95, "lab", "quiz", active=False, year=2)
assert result == ("Maya", 95, ("lab", "quiz"), False, {"year": 2})
```

- Before `/`: positional only.
- Between `/` and `*`: positional or keyword.
- `*tags`: collects remaining positional arguments into a tuple.
- After `*` or `*tags`: keyword only.
- `**details`: collects remaining keyword arguments into a dictionary.

Each parameter must receive at most one argument. Unknown keyword names fail unless captured by a dictionary-packing parameter. Positional parameters without defaults must have a supplied argument.

```python
def locate(row, col, *, label="seat"):
    return f"{label}: {row},{col}"

coordinates = [2, 7]
options = {"label": "desk"}
assert locate(*coordinates, **options) == "desk: 2,7"
# locate(2, row=7) would bind row twice and fail.
# locate(2, 7, "desk") would pass a keyword-only argument positionally.
```

### Default values are evaluated when def executes

```python
def collect(item, items=None):
    if items is None:
        items = []                    # create a new list for this call
    items.append(item)
    return items

assert collect("a") == ["a"]
assert collect("b") == ["b"]
```

If the default were `[]`, calls omitting the argument would mutate the same object. Unpacking a dictionary with `**` requires string keys, while unpacking with `*` uses iteration (dictionary iteration yields keys).

## Context Managers

### Learning goals

- Identify resource acquisition and release.
- Trace calls to `__enter__` and `__exit__`.
- Use `with` so cleanup occurs after success or failure.

### Key ideas

A context manager provides **automatic wrap-up**. Some operation must be finalized whether the body succeeds, returns early, or raises an exception: a file must close, a lock must release, or a database transaction must commit or roll back.

The `with` statement calls `__enter__()` before its body and `__exit__()` afterward. The value returned from `__enter__()` is bound by `as`. `__exit__()` receives exception information when the body fails. Returning a truthy value suppresses that exception; returning a falsy value allows it to continue. Suppression should be rare and deliberate.

The value of a context manager is not shorter syntax by itself. It moves fragile cleanup logic into one reusable abstraction that can be implemented and tested once. `contextlib.contextmanager` can build one from a generator: code before `yield` enters, the yielded value is supplied to the body, and code in `finally` exits.

### Example

```python
from contextlib import contextmanager

@contextmanager
def announced(label):
    print("start", label)
    try:
        yield label.upper()
    finally:
        print("finish", label)

with announced("review") as title:
    print(title)
```

```text
start review
REVIEW
finish review
```

**How it works.** Execution pauses at `yield` while the `with` body runs. The `finally` suite guarantees the closing message even if that body raises.

### What with does with an exception

```python
class Session:
    def __enter__(self):
        self.active = True
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.active = False
        if exc_type is not None:
            print(exc_type.__name__)
        return False                # propagate any exception

session = Session()
try:
    with session as current:
        assert current.active
        raise ValueError("bad record")
except ValueError:
    assert not session.active
```

```text
ValueError
```

The name after `as` receives the value returned by `__enter__`, not necessarily the manager. If entering succeeds, `__exit__` runs when leaving the suite, including through return or an exception. The three exception arguments are all None on normal exit. A truthy return suppresses an exception; a false return propagates it. If entering fails, that manager's exit method is not called.

```python
from contextlib import contextmanager

@contextmanager
def temporary_setting(settings, key, value):
    old = settings[key]
    settings[key] = value
    try:
        yield settings               # body of with runs at this suspension
    finally:
        settings[key] = old          # restore even if body raises

config = {"debug": False}
with temporary_setting(config, "debug", True):
    assert config["debug"]
assert not config["debug"]
```

### Redirect output temporarily for a unit test

```python
from contextlib import redirect_stdout
from io import StringIO

def report():
    print("3 tasks completed")

with redirect_stdout(StringIO()) as captured:
    report()                          # print writes to memory, not console
assert captured.getvalue() == "3 tasks completed\n"
```

The manager restores the previous destination on exit. A context manager can represent a temporary state change, not just resource ownership. Nested managers unwind in reverse order. Redirecting standard output affects process-global state, so avoid using it concurrently without care.

## Quick Review: Common Traps

### Class attributes and instance attributes

**Use.** Store shared constants on the class and per-object mutable state on the instance.

**Difference.** A class attribute is found through the class. An instance attribute can shadow it for one object.

```python
# Define a new type named Item.
class Item:
    category = "general"

x, y = Item(), Item()
x.category = "book"
print(x.category, y.category)
```

```text
book general
```

### Packing and unpacking

**Use.** Unpack an existing collection into a call; pack an unknown number of received arguments in a definition.

**Difference.** `f(*values)` spreads values out. `def f(*values)` gathers values into a tuple.

```python
def total(*values):
    return sum(values)

numbers = [2, 3, 4]
print(total(*numbers))
```

```text
9
```

### try/finally and with

**Use.** Use `with` when an object already knows how to manage its cleanup.

**Difference.** `finally` makes the caller write cleanup details. A context manager owns and reuses those details.

# Asymptotic Analysis and Searching

## Growth Rates

### Learning goals

- Count work as input size grows.
- Compare constant, logarithmic, linear, and quadratic growth.
- Ignore constant factors only when discussing asymptotic growth.

### Key ideas

More than one algorithm can solve the same problem, so we need a way to reason about tradeoffs before implementing every alternative. **Asymptotic analysis** describes how a resource—usually time or memory—grows as input size `n` grows.

Big-O gives an upper growth category. In ICS33, the most useful goal is usually a close-fitting category such as `O(1)`, `O(log n)`, `O(n)`, `O(n log n)`, or `O(n²)`. Constant multipliers and lower-order terms do not change the category: `3n + 8` is `O(n)`. This does not mean constants never matter in practice; it means asymptotic analysis deliberately focuses on growth for large inputs.

Analyze operations rather than lines of source code. A loop over `n` values is commonly linear if its body is constant-time. Nested independent `n` loops are commonly quadratic. Repeatedly halving a problem is logarithmic. Sequential blocks add costs; nested work multiplies them.

Python list indexing and `len(list)` are `O(1)`. Appending is **amortized O(1)**: an occasional resize is expensive, but a long sequence of appends averages constant work per append. Inserting or removing near the front is `O(n)` because later references must shift.

### Example

```python
def contains_duplicate(values):
    seen = set()
    for value in values:
        if value in seen:
            return True
        seen.add(value)
    return False
```

**Complexity.** With ordinary set behavior, each membership check and insertion is average `O(1)`. At most `n` values are visited, so time is average `O(n)` and extra memory is `O(n)`. Early return improves some actual runs but does not change the worst-case category.

```python
def all_pairs(values):
    pairs = []
    for left in values:
        for right in values:
            pairs.append((left, right))
    return pairs
```

**Complexity.** There are `n × n` iterations and `n²` stored pairs, so both time and result memory are `O(n²)`.

### Count work before naming a complexity

```python
def triangular_pairs(n):
    count = 0
    for i in range(n):
        for j in range(i):
            count += 1
    return count

assert triangular_pairs(5) == 10
```

The inner loop runs 0, 1, 2, ..., n-1 times: n(n-1)/2 increments, so the tight time growth is Θ(n²) and the auxiliary space is Θ(1). O(n²) is an upper bound, O(n³) also holds but is less informative. Ω is a lower bound; Θ is both. Drop constant factors and lower-order terms only for the asymptotic statement.

| Work pattern | Growth |
| --- | --- |
| One indexed list access | Θ(1) |
| Repeated halving | Θ(log n) |
| Visiting every item | Θ(n) |
| Sorting with comparison-based efficient algorithms, worst case | Θ(n log n) |
| All ordered pairs | Θ(n²) |
| Enumerating all subsets | Θ(2ⁿ) |

### Measure rather than guess small-input performance

```python
from timeit import timeit
from sys import getsizeof

for n in (100, 1000, 10000):
    values = list(range(n))
    print(n, timeit(lambda: -1 in values, number=100))
    print(getsizeof(values))         # shallow size, not all referenced integers
```

Timing includes hardware, runtime costs and input distribution. A list stores references in a resizable array; indexing is constant-time, inserting near the front moves elements, and append has amortized constant time. Distinguish total memory from auxiliary working memory and remember an output list may itself require linear space.

## Linear and Binary Search

### Learning goals

- Trace both algorithms one comparison at a time.
- State the sorted-data requirement for binary search.
- Choose the correct search for the available data.

### Key ideas

A **search key** is the value being sought. A **linear search** checks candidates in sequence. It needs no ordering and takes `O(n)` time in the worst case.

A **binary search** uses sorted order to eliminate half the remaining candidates after each comparison. It maintains a search interval and repeatedly checks its midpoint. Its worst-case time is `O(log n)`, but only if indexing is cheap and the data is already ordered by the same key.

Sorting merely to perform one binary search usually costs more than a linear search. Binary search pays off when data is already sorted or when many searches justify one sorting cost. A set or dictionary may offer average `O(1)` membership, but it gives up or changes other properties such as position-based access and may consume more memory. The right structure depends on the whole job.

Use a half-open interval `[low, high)`. It matches Python slicing, represents an empty interval when `low == high`, and avoids several off-by-one cases.

### Examples

```python
def linear_search(values, key):
    for index, value in enumerate(values):
        if value == key:
            return index
    return None

print(linear_search([8, 3, 9, 4], 9))
```

```text
2
```

```python
def binary_search(values, key):
    low = 0
    high = len(values)

    while low < high:
        middle = (low + high) // 2
        if values[middle] < key:
            low = middle + 1
        elif values[middle] > key:
            high = middle
        else:
            return middle
    return None

print(binary_search([3, 4, 8, 9, 12], 9))
```

```text
3
```

**How it works.** Every iteration preserves the invariant that any possible match lies in `[low, high)`. The interval becomes strictly smaller, so the loop terminates.

### Trace binary search with a half-open interval

```python
def first_at_least(values, target):
    low, high = 0, len(values)
    while low < high:
        middle = (low + high) // 2
        if values[middle] < target:
            low = middle + 1
        else:
            high = middle
    return low                      # insertion position; may be len(values)

assert first_at_least([2, 4, 4, 4, 8], 4) == 1
assert first_at_least([], 3) == 0
assert first_at_least([1, 3], 9) == 2
```

For target 4 in the first list: interval [0,5) becomes [0,2), then [0,1), then [1,1). Each step preserves the invariant: everything before low is smaller than the target and everything at or after high is at least the target. To check membership, test the resulting index is in bounds and the value equals the target.

Linear search best case Θ(1), worst Θ(n), average successful search Θ(n) under uniformly distributed hit locations. Ordinary exact-match binary search best Θ(1), worst Θ(log n) and typically logarithmic average under uniform hit locations; the lower-bound search above continues until the boundary is known. Sorting an unsorted list just to perform one search may cost more than scanning it. Repeated lookups can justify sorting once.

## Quick Review: Common Traps

### Worst case and one observed run

**Use.** Use asymptotic analysis to describe growth; use measurement to evaluate real implementations and inputs.

**Difference.** A fast observed run is evidence about that run. It does not prove a better growth category.

### O(log n) and O(n)

**Use.** Look for how much of the problem remains after one step.

**Difference.** Removing one candidate at a time is linear. Removing a constant fraction, such as half, is logarithmic.

### Sorted input and binary search

**Use.** Use binary search only when the ordering gives a valid direction after comparison.

**Difference.** On unsorted data, comparing with the middle does not tell you which half can be discarded.

# Databases and SQLite

## Tables and Keys

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A database stores persistent information and lets multiple operations retrieve or modify it reliably. In a **relational database**, information is represented by tables. A row represents one record; a column represents one attribute with a declared role or type.

A **primary key** uniquely identifies a row. A **foreign key** refers to a primary key or another eligible unique key in a related table, representing a relationship without duplicating the related data. Normalized designs separate distinct entities, such as students and courses, then use a junction table for a many-to-many enrollment relationship.

SQL is declarative: a query describes the result wanted rather than a step-by-step traversal. `SELECT` chooses columns, `FROM` chooses tables, `WHERE` filters rows, `JOIN` connects related rows, `GROUP BY` forms groups, and `ORDER BY` orders the final result.

`NULL` means missing or unknown, not zero or an empty string. Compare it with `IS NULL` or `IS NOT NULL`; `= NULL` does not behave like ordinary equality because SQL uses three-valued logic.

### Example

```sql
CREATE TABLE course (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE
);

CREATE TABLE lesson (
    id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES course(id),
    title TEXT NOT NULL
);

SELECT course.code, lesson.title
FROM lesson
JOIN course ON course.id = lesson.course_id
WHERE course.code = 'ICS 33'
ORDER BY lesson.id;
```

**How it works.** `lesson.course_id` records the relationship. The join follows it to retrieve the course code without storing that code redundantly in every lesson row.

### Model relationships without duplicating information

Consider students, classes, and enrollment records. Student names can repeat; an ID identifies one student. One student may enroll in many classes, and many students may enroll in the same class: a separate table represents this many-to-many relationship.

```sql
PRAGMA foreign_keys = ON;
CREATE TABLE student (
    student_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE class (
    class_id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE
);
CREATE TABLE enrollment (
    student_id INTEGER NOT NULL REFERENCES student(student_id),
    class_id INTEGER NOT NULL REFERENCES class(class_id),
    grade REAL CHECK (grade BETWEEN 0 AND 100),
    PRIMARY KEY (student_id, class_id)
);
INSERT INTO student VALUES (1, 'Maya'), (2, 'Leo');
INSERT INTO class VALUES (10, 'ICS31'), (11, 'ICS33');
INSERT INTO enrollment VALUES (1, 10, 94), (1, 11, NULL);
```

An enrollment must refer to existing records. The composite key prevents duplicate enrollment. NULL represents missing/unknown rather than zero or an empty string; a CHECK comparison evaluating to unknown does not alone prohibit NULL. Use NOT NULL for required fields.

```sql
SELECT s.name, c.code, e.grade
FROM enrollment AS e
JOIN student AS s ON s.student_id = e.student_id
JOIN class AS c ON c.class_id = e.class_id
WHERE e.grade IS NULL;
```

This yields Maya, ICS33, NULL. An inner join retains matching rows only; a LEFT JOIN from student to enrollment also retains Leo with NULL enrollment columns. A WHERE condition on the right table can inadvertently remove unmatched rows.

## SQL from Python

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Python’s `sqlite3` module connects to an SQLite database. A **connection** represents a database session and transaction state. A **cursor** executes SQL and iterates through result rows.

Never build SQL by inserting user text with f-strings or concatenation. Use **parameterized queries** with `?` placeholders. Parameters keep code separate from data, preventing quoting bugs and SQL injection.

A transaction groups changes into one unit. `commit()` makes them durable; `rollback()` discards them. Using a connection as a context manager commits when the block succeeds and rolls back when it raises. Closing a connection is separate from committing, so use `contextlib.closing()` or an explicit close when appropriate.

Database constraints remain important even when Python validates input. Constraints protect the data from every code path, including future programs and manual SQL.

### Example

```python
import sqlite3

connection = sqlite3.connect(":memory:")
connection.execute(
    "CREATE TABLE course(code TEXT PRIMARY KEY, title TEXT NOT NULL)"
)

# Commit on success or roll back on an exception; the connection remains open.
with connection:
    connection.execute(
        "INSERT INTO course(code, title) VALUES (?, ?)",
        ("ICS 33", "Intermediate Programming"),
    )

row = connection.execute(
    "SELECT title FROM course WHERE code = ?", ("ICS 33",)
).fetchone()
print(row[0])
connection.close()
```

```text
Intermediate Programming
```

**How it works.** The one-item parameter tuple needs its comma. The transaction context commits the insertion after the block finishes normally.

### Execute changes and inspect their effects

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("CREATE TABLE item (id INTEGER PRIMARY KEY, name TEXT, stock INTEGER CHECK(stock >= 0))")
    with db:                         # transaction commits unless an error escapes
        db.executemany("INSERT INTO item VALUES (?, ?, ?)",
                       [(1, "pen", 7), (2, "book", 5)])
        db.execute("UPDATE item SET stock = stock - ? WHERE id = ?", (2, 1))
        rows = db.execute("SELECT name, stock FROM item ORDER BY id").fetchall()
        assert rows == [("pen", 5), ("book", 5)]
        db.execute("DELETE FROM item WHERE id = ?", (2,))
    try:
        with db:
            db.execute("UPDATE item SET stock = -1 WHERE id = 1")
    except sqlite3.IntegrityError:
        pass
    assert db.execute("SELECT stock FROM item").fetchone() == (5,)
```

A connection used as a context manager controls transactions; it does not close itself. Use `closing` or an explicit close. A file path rather than `:memory:` makes data persistent. Without WHERE, UPDATE and DELETE target all rows. Parameter placeholders represent values, not SQL identifiers. Aggregate functions such as COUNT(*) count rows while COUNT(column) skips NULL; GROUP BY forms groups before aggregation.

## Quick Review: Common Traps

### Primary keys and foreign keys

**Use.** Use a primary key to identify one row and a foreign key to refer to that row from another table.

**Difference.** A primary key is unique in its own table. A foreign key may repeat because many rows may refer to the same parent.

### SQL text and query parameters

**Use.** Put SQL structure in the SQL string and runtime values in the parameter sequence.

**Difference.** A parameter is data, not a fragment of SQL syntax.

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as connection:
    connection.execute("CREATE TABLE course(code TEXT PRIMARY KEY, title TEXT)")
    connection.execute("INSERT INTO course VALUES (?, ?)", ("ICS 33", "Intermediate Programming"))
    code = "ICS 33"
    cursor = connection.execute("SELECT title FROM course WHERE code = ?", (code,))
    print(cursor.fetchone()[0])
```

```text
Intermediate Programming
```

The SQL text is fixed. The tuple supplies a value for the placeholder; its comma makes it a one-element tuple. The connection is opened and closed within this example.

### fetchone and fetchall

**Use.** Use `fetchone()` when at most one row is expected and iterate the cursor for a stream of results.

**Difference.** `fetchone()` returns one row or `None`. `fetchall()` builds a list of all remaining rows.

# Comprehensions and Iteration

## Comprehensions

### Learning goals

- Translate a loop into a simple comprehension.
- Identify the produced value, source iterable, and filter.
- Use a normal loop when the expression becomes hard to read.

### Key ideas

A comprehension builds a collection by describing where its values come from, how they are transformed, and optionally which values are kept. The clauses run in the same conceptual order as the equivalent nested loops.

- `[expression for item in iterable]` builds a list.
- `{expression for item in iterable}` builds a set.
- `{key: value for item in iterable}` builds a dictionary.
- `(expression for item in iterable)` creates a generator expression and produces values lazily.

Place an `if` after the `for` to filter. A conditional expression before the `for` transforms every input by choosing one of two output values. These two uses of `if` solve different problems.

Shorter code is not automatically better. A comprehension is strongest when it expresses one clear pipeline. If it has side effects, deeply nested clauses, or complex branching, an ordinary loop usually communicates the intent better.

Comprehensions have their own local scope in Python 3, so their loop variable does not leak into the surrounding scope.

### Examples

```python
scores = [82, 59, 91, 82]
passing = [score for score in scores if score >= 60]
labels = ["pass" if score >= 60 else "retry" for score in scores]
unique_passing = {score for score in scores if score >= 60}

print(passing)
print(labels)
print(unique_passing)
```

```text
[82, 91, 82]
['pass', 'retry', 'pass', 'pass']
{82, 91}
```

**How it works.** The first and third comprehensions filter. The second visits every score and transforms it into a label. The set removes the duplicate 82.

```python
courses = [("ICS 33", 4), ("ICS 45C", 4)]
units_by_code = {code: units for code, units in courses}
print(units_by_code["ICS 33"])
```

```text
4
```

### Translate nested loops clause by clause

```python
rows = [[2, -1], [4, 2], []]
positive = [number for row in rows for number in row if number > 0]
assert positive == [2, 4, 2]

distinct = {number for row in rows for number in row}
assert distinct == {2, -1, 4}

lengths = {i: len(row) for i, row in enumerate(rows)}
assert lengths == {0: 2, 1: 2, 2: 0}
```

Read the clauses in order: for each row, for each number in that row, if the condition succeeds, evaluate the initial expression. A set comprehension removes duplicate values; dictionary comprehensions replace earlier values for repeated keys. The iteration variable of a comprehension does not leak into the surrounding scope in Python 3.

A tuple is hashable only when its elements are hashable. A frozenset is hashable; a set, list and dictionary are not. Hashable objects need stable hashes consistent with their equality, not merely a method named `__hash__`.

## Iterables and Iterators

### Learning goals

- Distinguish an iterable from an iterator.
- Trace `iter()` and repeated `next()` calls.
- Explain why an exhausted iterator does not restart automatically.

### Key ideas

An **iterable** can produce an iterator when passed to `iter()`. An **iterator** produces one value at a time when passed to `next()` and raises `StopIteration` when exhausted. A `for` loop performs this protocol automatically.

An iterable such as a list can usually create a fresh iterator many times. An iterator is stateful and normally single-use; `iter(iterator)` returns that same iterator. This explains why a second loop over an exhausted iterator produces nothing.

Custom iteration separates a collection from the traversal state. The collection’s `__iter__()` can return a separate iterator object whose `__next__()` advances. A simpler iterator may implement both methods itself, but then it is not independently restartable.

Modifying a collection while iterating over it can skip values, repeat work, or trigger an error depending on the type. Iterate over a copy or build a new result when structural changes are needed.

### Example

```python
# Define a new type named Countdown.
class Countdown:
    def __init__(self, start):
        self._next = start

    def __iter__(self):
        return self

    def __next__(self):
        if self._next == 0:
            raise StopIteration
        value = self._next
        self._next -= 1
        return value

countdown = Countdown(3)
print(next(countdown))
print(list(countdown))
print(list(countdown))
```

```text
3
[2, 1]
[]
```

**How it works.** The first `next()` consumes 3. Converting the iterator to a list consumes 2 and 1. The final conversion starts from the already exhausted state.

### Build a reusable iterable with independent iterators

```python
class Countdown:
    def __init__(self, start):
        self.start = start

    def __iter__(self):
        return CountdownIterator(self.start)

class CountdownIterator:
    def __init__(self, remaining):
        self.remaining = remaining

    def __iter__(self):
        return self                 # iterators are themselves iterable

    def __next__(self):
        if self.remaining <= 0:
            raise StopIteration
        value = self.remaining
        self.remaining -= 1
        return value

numbers = Countdown(3)
a, b = iter(numbers), iter(numbers)
assert next(a) == 3
assert next(a) == 2
assert next(b) == 3
assert list(a) == [1]
assert list(a) == []
assert list(numbers) == [3, 2, 1]
```

A for loop asks for an iterator once, then repeatedly calls next until StopIteration. It does not require indexing or known length. An iterable can create fresh iterators; a one-shot iterator typically returns itself. Once exhausted, an iterator should remain exhausted. `next(iterator, default)` avoids an exception when the sequence ends.

### Implement a general stepped interval

```python
import operator

class Interval:
    def __init__(self, start, stop=None, step=1):
        if stop is None:
            start, stop = 0, start
        self.start = operator.index(start)
        self.stop = operator.index(stop)
        self.step = operator.index(step)
        if self.step == 0:
            raise ValueError("step must be nonzero")

    def __iter__(self):
        return IntervalCursor(self)

class IntervalCursor:
    def __init__(self, interval):
        self.current = interval.start
        self.stop = interval.stop
        self.step = interval.step

    def __iter__(self):
        return self

    def __next__(self):
        if self.step > 0 and self.current >= self.stop:
            raise StopIteration
        if self.step < 0 and self.current <= self.stop:
            raise StopIteration
        value = self.current
        self.current += self.step
        return value

assert list(Interval(4)) == [0, 1, 2, 3]
assert list(Interval(2, 9, 3)) == [2, 5, 8]
assert list(Interval(8, 2, -2)) == [8, 6, 4]
assert list(Interval(2, 8, -2)) == []
```

Validation occurs before iteration begins. The interval stores a description of the sequence rather than a list of all values. The iterator keeps only its current position, end and step. Separate objects allow overlapping iterations without interfering. Compare with a generator-based implementation: it would let Python maintain the suspended current position for you.

## Quick Review: Common Traps

### Filtering and conditional expressions

**Use.** Filter to omit inputs; use a conditional expression to produce an output for every input.

**Difference.** The location of `if` changes the meaning.

```python
values = [-2, 0, 3]
print([x for x in values if x > 0])
print([x if x > 0 else 0 for x in values])
```

```text
[3]
[0, 0, 3]
```

### Iterable and iterator

**Use.** Ask an iterable for a new iterator when you want a fresh traversal.

**Difference.** An iterable describes something traversable. An iterator remembers one traversal’s current position.

### StopIteration and return values

**Use.** Let iteration machinery handle `StopIteration`.

**Difference.** Returning `None` is an ordinary produced value. Raising `StopIteration` signals that no next value exists.

# Generators and Lazy Evaluation

## Yield and Generator Expressions

### Learning goals

- Explain why calling a generator function does not run its body immediately.
- Trace suspension and resumption around `yield`.
- Recognize the memory benefit of producing values lazily.

### Key ideas

A function containing `yield` is a **generator function**. Calling it creates a generator object without executing the body. Each `next()` resumes execution until the next `yield`, produces that value, and suspends the frame with its local state intact. Reaching `return` or the end raises `StopIteration`.

Generators make producer code readable without constructing a custom iterator class. They are **lazy**: work happens only when a consumer asks for another value. This can reduce memory from `O(n)` to `O(1)` for streaming transformations and can represent sequences too large—or infinite—to store.

Laziness also moves the time and place where exceptions occur. Creating a generator may succeed even if consuming its first value will fail. Debug and test both generator construction and iteration.

A generator is an iterator and is single-use. A generator expression uses comprehension-like syntax with parentheses and has the same lazy behavior.

### Examples

```python
def squares(limit):
    print("started")
    for number in range(limit):
        yield number * number

values = squares(3)
print("created")
print(next(values))
print(list(values))
```

```text
created
started
0
[1, 4]
```

**How it works.** Calling `squares(3)` creates the generator but prints nothing. The first `next()` starts its body. `list()` consumes the remaining suspended computation.

```python
total = sum(number * number for number in range(5))
print(total)
```

```text
30
```

**How it works.** `sum()` pulls one square at a time, so no list of squares is built.

### Suspension is not a return

```python
def running_total(values):
    total = 0
    for value in values:
        total += value
        yield total                 # suspend local frame with total preserved

g = running_total([3, 2, 7])
assert next(g) == 3
assert next(g) == 5
assert next(g) == 12
assert next(g, None) is None
```

Calling the function creates a generator; the body first runs when next resumes it. Yield gives one result and pauses. Return terminates the generator. A generator expression evaluates its outermost iterable expression at creation, but computes produced elements on demand.

```python
def natural_numbers():
    n = 0
    while True:
        yield n
        n += 1

from itertools import islice
assert list(islice(natural_numbers(), 4)) == [0, 1, 2, 3]
```

An infinite generator has no natural end. Do not materialize all its values with list or sum. A lazy algorithm can still consume large memory if a stage retains all previous values or sorts an entire input.

## Combining Generators

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Small generators can form a pipeline in which each stage handles one responsibility: read records, parse them, filter them, and transform them. Because each stage requests values from the previous one, the pipeline can process large inputs with bounded memory.

`yield from iterable` delegates production to another iterable. It replaces a simple loop that yields every value and also participates in the full generator protocol. For ordinary ICS33 use, read it as “yield each value from here.”

The `itertools` module supplies composable iterator tools. `islice()` takes a bounded portion without requiring ordinary slicing. `chain()` connects iterables. `count()` can generate an infinite arithmetic sequence. Consumers of infinite iterators must include a stopping rule.

Be careful when two consumers share one iterator. The consumers do not each receive all values; they advance the same state. Use a fresh generator for each consumer or `itertools.tee()` when duplication is truly required, understanding that `tee()` may buffer values.

### Example

```python
from itertools import islice

def integers(start=0):
    while True:
        yield start
        start += 1

def even(values):
    for value in values:
        if value % 2 == 0:
            yield value

def squared(values):
    for value in values:
        yield value * value

pipeline = squared(even(integers(1)))
print(list(islice(pipeline, 4)))
```

```text
[4, 16, 36, 64]
```

**How it works.** `islice()` asks for four outputs. Each request flows backward through `squared`, `even`, and `integers`; odd integers are discarded without building intermediate collections.

```python
def flatten(groups):
    for group in groups:
        yield from group

print(list(flatten([[1, 2], [], [3]])))
```

```text
[1, 2, 3]
```

### Compose producer, transformer and consumer

```python
def clean(lines):
    for line in lines:
        line = line.strip()
        if line:
            yield line

def numbers(lines):
    for line in lines:
        yield int(line)

def selected(values):
    for value in values:
        if value >= 10:
            yield value

stream = selected(numbers(clean([" 7", "", "12 ", "18"])))
assert next(stream) == 12
assert list(stream) == [18]
```

Each consumer pulls one value from the stage above. Separate parsing, selection and transformation so any iterable can supply input. This lets the same stages work with a file or an in-memory test list.

```python
from itertools import chain, count, islice, takewhile

def batches():
    yield from (1, 2)
    yield from (3, 4)

assert list(batches()) == [1, 2, 3, 4]
assert list(chain("ab", "c")) == ["a", "b", "c"]
assert list(islice(count(10, 2), 3)) == [10, 12, 14]
assert list(takewhile(lambda n: n < 5, [2, 4, 8, 1])) == [2, 4]
assert list(zip([1, 2], ["a"])) == [(1, "a")]
```

`yield from` delegates iteration to a sub-iterable. `map`, `filter`, `enumerate`, `zip` and itertools utilities produce values progressively; zip normally ends at the shortest input. Takewhile stops at the first false predicate, unlike filter.

## Quick Review: Common Traps

### Calling a generator and running it

**Use.** Call the function to obtain a generator, then iterate it to perform the work.

**Difference.** A generator call creates suspended computation. `next()` resumes it.

### List comprehension and generator expression

**Use.** Use a list when values must be stored or reused. Use a generator expression for one streaming pass.

**Difference.** A list comprehension is eager and reusable. A generator expression is lazy and single-use.

### yield and return

**Use.** Use `yield` to produce a value and preserve state for a later request.

**Difference.** `yield` suspends. `return` permanently ends the generator.

# Python's Data Model and Inheritance

## Special Methods and Hashing

### Learning goals

- Connect Python syntax with the special method it invokes.
- Maintain the equality-and-hash contract.
- Recognize why mutable values are usually not hashable.

### Key ideas

Python’s **data model** connects language syntax and built-in functions to special methods. `len(x)` asks `x.__len__()`, `x + y` begins with `x.__add__(y)`, iteration asks for `__iter__()`, and readable representations use `__str__()` or `__repr__()`.

Special methods let user-defined objects participate naturally in Python, but only when the operation has a clear meaning. `__repr__` should be an unambiguous developer-facing representation. `__str__` may be friendlier. For an unsupported binary operand, return `NotImplemented` rather than raising immediately; Python may try the reflected operation or its normal fallback.

Equality and hashing form a contract. Objects that compare equal must have the same hash. Hashable keys should not change in a way that changes equality while stored in a set or dictionary. Mutable value objects are therefore commonly unhashable. An immutable value object can hash the tuple of fields used by `__eq__`.

Truth testing first uses `__bool__()` if present, otherwise `__len__()`, otherwise the object is truthy. This illustrates a central Python idea: Python exposes mechanics so our types can integrate with the language, but the behavior should match users’ expectations.

### Example

```python
# Define a new type named Course.
class Course:
    def __init__(self, code):
        self.code = code

    def __repr__(self):
        return f"Course({self.code!r})"

    def __eq__(self, other):
        if not isinstance(other, Course):
            return NotImplemented
        return self.code == other.code

    def __hash__(self):
        return hash(self.code)

first = Course("ICS 33")
second = Course("ICS 33")
print(first == second)
print({first, second})
```

```text
True
{Course('ICS 33')}
```

**How it works.** Equality and hashing use the same immutable code. The set recognizes the two instances as one value.

### Build a small sequence with useful protocols

```python
class ReadingSeries:
    def __init__(self, readings):
        self._readings = tuple(readings)

    def __len__(self):
        return len(self._readings)

    def __getitem__(self, key):
        result = self._readings[key]    # key can be an integer or a slice
        if isinstance(key, slice):
            return ReadingSeries(result)
        return result

    def __iter__(self):
        return iter(self._readings)

    def __contains__(self, value):
        return value in self._readings

    def __repr__(self):
        return f"ReadingSeries({self._readings!r})"

r = ReadingSeries([6, 9, 12])
assert len(r) == 3 and bool(r)
assert r[-1] == 12
assert list(r[::2]) == [6, 12]
assert 9 in r
assert not ReadingSeries([])
```

`len` requires a nonnegative integer. Truth testing prefers `__bool__` (must return bool), then `__len__`, otherwise defaults to true. Indexing passes the key to `__getitem__`; slicing passes a slice object with start, stop and step attributes. For old-style sequence iteration without `__iter__`, Python tries integer indices starting at zero until IndexError. Membership uses `__contains__`, falling back to iteration or sequence indexing. Assigning/deleting indexed values uses `__setitem__` and `__delitem__`.

### Equality, ordering, hashing and reflected operators

```python
from functools import total_ordering

@total_ordering
class Score:
    def __init__(self, points):
        self._points = points

    def __eq__(self, other):
        if not isinstance(other, Score):
            return NotImplemented
        return self._points == other._points

    def __lt__(self, other):
        if not isinstance(other, Score):
            return NotImplemented
        return self._points < other._points

    def __add__(self, other):
        if isinstance(other, int):
            return Score(self._points + other)
        return NotImplemented

    __radd__ = __add__

assert Score(5) == Score(5)
assert Score(5) is not Score(5)
assert Score(5) <= Score(6)
assert 2 + Score(5) == Score(7)
```

`NotImplemented` gives Python a chance to try a compatible reflected operation; it is not the exception NotImplementedError. Ordering can fail with TypeError if neither operand supports it. A class that defines equality without hashing typically becomes unhashable. Equal hashable objects must have equal hashes, but unequal objects may collide. Do not hash mutable equality-defining state. `__iadd__` may mutate and return the original object or return a replacement; if absent Python falls back to ordinary addition and rebinding. `__str__` is human-facing, `__repr__` is a diagnostic representation.

### Operator dispatch in more detail

| Expression | Primary method | Other possibility |
| --- | --- | --- |
| -x | __neg__ | unary operator |
| +x | __pos__ | unary operator |
| x - y | __sub__ | y.__rsub__(x) |
| x * y | __mul__ | y.__rmul__(x) |
| x / y | __truediv__ | y.__rtruediv__(x) |
| x // y | __floordiv__ | y.__rfloordiv__(x) |
| x % y | __mod__ | y.__rmod__(x) |
| x ** y | __pow__ | y.__rpow__(x) |
| x < y | __lt__ | y.__gt__(x) |
| x <= y | __le__ | y.__ge__(x) |

When operand types differ and the right operand is a proper subclass with an overriding reflected implementation, its implementation may have priority. Python does not automatically derive <= from < and == unless you use an implementation such as total_ordering. If both equality implementations return NotImplemented, == falls back to identity and != falls back to nonidentity.

```python
class TemperatureChange:
    def __init__(self, degrees):
        self.degrees = degrees

    def __neg__(self):
        return TemperatureChange(-self.degrees)

    def __sub__(self, other):
        if isinstance(other, TemperatureChange):
            return TemperatureChange(self.degrees - other.degrees)
        return NotImplemented

a = TemperatureChange(7)
assert (-a).degrees == -7
assert (a - TemperatureChange(3)).degrees == 4
```

## Inheritance and Method Resolution

### Learning goals

- Trace attribute lookup through a class hierarchy.
- Use overriding for compatible specialized behavior.
- Prefer composition when the relationship is not truly substitutable.

### Key ideas

Inheritance states that a subclass is a specialized kind of its base class and may reuse or override behavior. `super()` delegates to the next implementation in the **method resolution order (MRO)**; it does not simply mean “call my parent” in every multiple-inheritance design.

Python computes a consistent MRO so each class appears once and local ordering is respected. `Class.__mro__` reveals it. Cooperative methods call `super()` with compatible signatures so every participating class gets a turn.

Use inheritance for a real substitutability relationship: code that accepts the base type should still behave correctly with the subtype. Use **composition** when one object merely contains or uses another. Composition often exposes a smaller, safer interface than inheriting every operation from a built-in container.

Overriding should preserve the base method’s contract. A subclass that strengthens preconditions or changes the meaning of a result can surprise callers even when the code runs.

### Example

```python
# Define a new type named Notifier.
class Notifier:
    def send(self, message):
        return f"sent: {message}"

class LoggedNotifier(Notifier):
    def __init__(self):
        self.log = []

    def send(self, message):
        self.log.append(message)
        return super().send(message)

notifier = LoggedNotifier()
print(notifier.send("Quiz ready"))
print(notifier.log)
```

```text
sent: Quiz ready
['Quiz ready']
```

**How it works.** The override extends the behavior, then delegates the original sending behavior through `super()`.

```python
# Define a new type named Queue.
class Queue:
    def __init__(self):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        return self._items.pop(0)
```

**How it works.** This queue uses composition instead of inheriting from `list`, so callers cannot accidentally use unrelated list operations as part of the queue interface.

### One cooperative chain with multiple inheritance

```python
class Base:
    def run(self):
        return ["base"]

class Audit(Base):
    def run(self):
        return ["audit"] + super().run()

class Validate(Base):
    def run(self):
        return ["validate"] + super().run()

class Job(Audit, Validate):
    pass

assert Job().run() == ["audit", "validate", "base"]
print([cls.__name__ for cls in Job.__mro__])
# ['Job', 'Audit', 'Validate', 'Base', 'object']
```

```text
['Job', 'Audit', 'Validate', 'Base', 'object']
```

The MRO is a consistent linearization of bases that keeps subclasses before their ancestors and respects declared local base order. In the diamond hierarchy above, cooperative super calls run Base once. A direct call such as Base.run(self) bypasses the next class in the MRO. If a subclass defines its own initializer it must explicitly delegate base initialization as needed. Use `isinstance` for subclass-aware tests and `issubclass` for classes. Prefer composition when an object needs another object's service rather than truly being a subtype.

## Quick Review: Common Traps

### __repr__ and __str__

**Use.** Make `repr()` useful for developers and `str()` useful for users.

**Difference.** Interactive containers commonly display their elements with `repr()`. `print(object)` prefers `str()`.

### Equality, identity, and hashing

**Use.** Use `==` for equal values and `is` for the same object or a singleton such as `None`.

**Difference.** Hashing does not define equality, but equal objects must hash equally.

### Inheritance and composition

**Use.** Inherit for an “is-a” relationship with substitutable behavior. Compose for a “has-a” implementation relationship.

**Difference.** Inheritance exposes inherited operations. Composition exposes only the operations you choose.

# Recursion and Memoization

## Recursive Calls and Runtime

### Learning goals

- Identify base and recursive cases.
- Trace the call stack and returned values.
- Estimate how repeated recursive calls affect runtime.

### Key ideas

A recursive solution has one or more **base cases** with direct answers and recursive cases that reduce the problem toward them. A recursive call is mechanically an ordinary function call: the caller pauses, a new local scope runs, and the caller resumes after receiving a result.

**Direct recursion** means a function calls itself. **Mutual recursion** means functions call one another. **Single recursion** makes at most one recursive call from each call; **multiple recursion** may branch into several calls.

Each active call consumes a stack frame. A linear recursive chain therefore commonly uses `O(n)` stack memory even when each frame stores constant information. Python has a recursion-depth limit and deliberately does not perform tail-call elimination, because preserving calls makes tracebacks more informative. A tail-recursive rewrite therefore does not solve deep-recursion limits in Python.

Analyze both number of calls and work per call. Slicing `values[1:]` inside `n` recursive calls copies progressively smaller lists and can turn an apparently linear algorithm into `O(n²)` time. Passing an index avoids those copies.

### Example

```python
def nested_sum(value):
    if not isinstance(value, list):
        return value
    return sum(nested_sum(element) for element in value)

print(nested_sum([1, [2, [3]], 4]))
```

```text
10
```

**How it works.** A number is a base case. A list recursively sums each contained value. Recursion follows nesting depth, which is the part of this structure that is not known beforehand.

```python
def factorial(n):
    if n < 0:
        raise ValueError("n must be nonnegative")
    if n == 0:
        return 1
    return n * factorial(n - 1)

print(factorial(5))
```

```text
120
```

**How it works.** Calls descend to `factorial(0)`. Multiplications occur as results return: `1`, `1`, `2`, `6`, `24`, `120`.

### Design a recursive solution for nested data

```python
def sum_leaves(tree):
    if isinstance(tree, int):         # a leaf is already a complete answer
        return tree
    total = 0
    for child in tree:
        total += sum_leaves(child)    # each child is a smaller subtree
    return total

assert sum_leaves([2, [3, [4]], 1]) == 10
```

Call count grows with the total number of nodes, while peak stack space depends on maximum nesting depth. An empty list contributes zero. Cycles violate the assumption that a child subtree is smaller; handle visited identities when processing arbitrary graph-shaped data.

```python
def power(base, exponent):
    if exponent == 0:
        return 1
    half = power(base, exponent // 2)
    square = half * half
    return square if exponent % 2 == 0 else square * base

assert power(3, 5) == 243
```

For nonnegative integer exponents, repeated halving needs logarithmically many calls and multiplications (ignoring growing integer arithmetic cost). Computing the same half twice would destroy that benefit. Python does not generally eliminate tail-recursive calls; an iterative loop avoids stack growth for simple repetitions.

### Tail recursion and a public wrapper

```python
def factorial(n):
    if n < 0:
        raise ValueError("negative factorial")

    def step(remaining, product):
        if remaining == 0:
            return product
        return step(remaining - 1, product * remaining)

    return step(n, 1)

assert factorial(5) == 120
```

The recursive call is the last thing step does. Its arguments carry all intermediate state: (5,1), (4,5), (3,20), (2,60), (1,120), (0,120). A public wrapper validates the initial argument and supplies the accumulator so callers cannot give it an inconsistent value. Tail-call elimination could allow constant stack space in languages supporting it; Python will still retain the stack frames.

## Memoization

### Learning goals

- Identify overlapping subproblems.
- Cache results using arguments as keys.
- Explain the memory-for-time tradeoff.

### Key ideas

Multiple recursion becomes expensive when it repeatedly solves the same subproblem. **Memoization** stores results by arguments and reuses them. It trades memory for time.

The direct recursive Fibonacci function has exponentially many calls because its call tree repeats values such as `fib(3)`. Memoization reduces the number of distinct subproblems to `n + 1`, producing `O(n)` time and `O(n)` cached results. The active stack is still `O(n)`.

`functools.cache` or `lru_cache` can memoize calls whose arguments are hashable. Memoization is safest for function-like computations whose answer depends only on arguments. Caching a result that also depends on mutable global state, current time, or file contents can return stale answers.

Dynamic programming often computes the same recurrence iteratively, which can remove recursion overhead and reduce memory when older results are no longer needed.

### Examples

```python
from functools import cache

@cache
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

print(fibonacci(35))
print(fibonacci.cache_info())
```

```text
9227465
CacheInfo(hits=33, misses=36, maxsize=None, currsize=36)
```

**How it works.** Only inputs 0 through 35 are computed. Later requests for those inputs return their stored values.

```python
def fibonacci_iterative(n):
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous
```

**Complexity.** This version uses `O(n)` time and `O(1)` extra memory.

### Cache based on the whole subproblem

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def paths(row, column):
    if row == 0 or column == 0:
        return 1
    return paths(row - 1, column) + paths(row, column - 1)

assert paths(3, 3) == 20
print(paths.cache_info())
```

```text
CacheInfo(hits=4, misses=15, maxsize=None, currsize=15)
```

For nonnegative coordinates, the function counts paths using up/right moves. Many branches request the same pair of coordinates, so caching reduces repeated work to at most (row+1)(column+1) states. Cache keys must represent all relevant inputs, including any changing external state. Inputs to lru_cache must be hashable; a cache can hold onto arguments and results and may grow indefinitely when maxsize=None.

### Implement a per-call cache without a decorator

```python
def fib(n):
    if n < 0:
        raise ValueError("negative index")
    cache = {0: 0, 1: 1}

    def solve(i):
        if i not in cache:
            cache[i] = solve(i - 1) + solve(i - 2)
        return cache[i]

    return solve(n)

assert fib(0) == 0
assert fib(10) == 55
assert fib(30) == 832040
```

The dictionary lives in the enclosing invocation and is reused by all recursive frames of solve. For one fib(n), n+1 distinct states suffice. Complexity is linear in the number of additions, though large integer arithmetic costs increase as the computed numbers grow.

## Quick Review: Common Traps

### Base case and progress

**Use.** Confirm every recursive path reaches a base case.

**Difference.** Merely changing an argument is not enough; it must move toward a terminating case.

### Recursion depth and total calls

**Use.** Analyze the longest active chain for stack memory and all calls for time.

**Difference.** Fibonacci has linear depth but exponentially many calls without caching.

### Memoization and mutable state

**Use.** Cache stable computations determined by hashable arguments.

**Difference.** A cache remembers an old answer; it does not know when hidden external dependencies change.

# Functional Programming

## Lambdas and Higher-Order Functions

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Functions are objects. They can be stored in collections, passed as arguments, and returned from functions. A **higher-order function** receives or returns another function. This lets an algorithm separate its stable traversal logic from a caller-supplied policy.

A `lambda` creates a small anonymous function from one expression. It is useful as a short `key` or callback. If behavior needs a name, documentation, statements, or reuse, `def` is clearer.

`map()` lazily transforms values and `filter()` lazily keeps values. Comprehensions often read more directly for simple cases, but higher-order functions become valuable when the function itself is already an object supplied from elsewhere.

Closures retain bindings from enclosing scopes. Be careful when closures are created in a loop: they capture the variable’s binding, not a snapshot of its value. Bind the current value as a default argument or use a helper function.

### Examples

```python
courses = [
    {"code": "ICS 45C", "units": 4},
    {"code": "ICS 33", "units": 4},
]

ordered = sorted(courses, key=lambda course: course["code"])
print([course["code"] for course in ordered])
```

```text
['ICS 33', 'ICS 45C']
```

```python
def multiplier(factor):
    def multiply(value):
        return factor * value
    return multiply

triple = multiplier(3)
print(triple(7))
```

```text
21
```

**How it works.** `triple` retains the enclosing `factor` binding after `multiplier()` returns.

### A function can select behavior

```python
def transform(values, operation):
    return [operation(value) for value in values]

def make_threshold(minimum):
    return lambda value: value >= minimum

assert transform([2, 5], lambda n: n * 3) == [6, 15]
assert list(filter(make_threshold(4), [2, 4, 7])) == [4, 7]
assert sorted(["pear", "fig", "apple"], key=len) == ["fig", "pear", "apple"]
```

A lambda is a function defined by one expression, with the same lexical scope rules as def. A closure captures bindings, not frozen copies of their values.

```python
late = [lambda: i for i in range(3)]
fixed = [lambda i=i: i for i in range(3)]
assert [f() for f in late] == [2, 2, 2]
assert [f() for f in fixed] == [0, 1, 2]
```

A pure function produces results from inputs without externally visible mutation or I/O. Pure computation is easier to compose and cache than an effectful operation. Python is multi-paradigm: use imperative code when clearer.

### Generate another behavior instead of duplicating a loop

```python
def negate(predicate):
    def opposite(*args, **kwargs):
        return not predicate(*args, **kwargs)
    return opposite

is_even = lambda x: x % 2 == 0
assert list(filter(negate(is_even), [1, 2, 3, 4])) == [1, 3]
assert list(map(lambda a, b: a - b, [8, 7, 6], [3, 5])) == [5, 2]
```

map accepts several input iterables and calls the function with one argument per iterable, stopping at the shortest by default. Negating a predicate changes the criterion without changing the traversal. Function composition can likewise construct reusable processing steps without a separate near-identical function for each case.

## Partial Application

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

**Partial application** fixes some arguments now and returns a callable that accepts the remaining arguments later. It adapts a general function to a narrower role without rewriting the underlying behavior.

`functools.partial(function, *args, **kwargs)` stores supplied arguments. Later positional arguments follow the stored positional ones; later keyword arguments can override stored keywords. This is useful when an API expects a one-argument callback but the reusable function needs configuration.

Function composition connects an output to another function’s input. Python does not require a dedicated composition operator; a small function or generator pipeline is often clearest. Keep pipelines readable and ensure adjacent stages agree about types and error behavior.

Pure functions—whose result depends only on arguments and which avoid externally visible side effects—are easier to test, cache, and combine. Python is multi-paradigm, so the goal is not to eliminate mutation, but to place it deliberately at clear boundaries.

### Example

```python
from functools import partial

def total(price, quantity, *, tax_rate):
    return price * quantity * (1 + tax_rate)

california_total = partial(total, tax_rate=0.0725)
one_book = partial(california_total, 20)

print(round(one_book(3), 2))
```

```text
64.35
```

**How it works.** The first partial fixes the tax rate. The second fixes the price. The final call supplies only the quantity.

```python
def compose(outer, inner):
    return lambda value: outer(inner(value))

clean_length = compose(len, str.strip)
print(clean_length("  ICS 33  "))
```

```text
6
```

### Adapt a callable and combine computations

```python
from functools import partial, reduce
from operator import mul

def convert(amount, *, factor, offset=0):
    return amount * factor + offset

fahrenheit = partial(convert, factor=1.8, offset=32)
assert fahrenheit(0) == 32
assert fahrenheit(100) == 212

def compose(outer, inner):
    return lambda value: outer(inner(value))

assert compose(str, abs)(-12) == "12"
assert reduce(mul, [2, 3, 4], 1) == 24
```

Partial application returns a callable with some arguments remembered; currying instead turns a multi-argument operation into chained single-argument functions. Reduce combines items into one accumulated result; an initial value handles an empty iterable. For simple sums or products, prefer clearer specialized functions when available.

## Quick Review: Common Traps

### Calling a function and passing a function

**Use.** Pass `key=str.lower` when another function should call it later.

**Difference.** `str.lower` is a function descriptor; `text.lower()` calls it now and produces a string.

### Lambda and def

**Use.** Use a lambda for one short local expression. Use `def` for nontrivial named behavior.

**Difference.** A lambda is still a function, but its body is limited to one expression.

### Late binding in closures

```python
functions = [lambda x, factor=factor: x * factor for factor in range(3)]
print([function(10) for function in functions])
```

```text
[0, 10, 20]
```

**How it works.** Each default captures the current object during that iteration instead of looking up the final loop binding later.

# Decorators

## Wrapping Functions

### Learning goals

- Describe a decorator as a function transformation.
- Preserve the wrapped function's metadata and call behavior.
- Trace decoration time separately from call time.

### Key ideas

A decorator transforms a function or class at definition time. The syntax `@decorate` above a definition is approximately equivalent to assigning `name = decorate(name)` immediately after the definition.

A common function decorator returns a **wrapper** that runs code before or after calling the original function. `*args` and `**kwargs` let the wrapper forward varied calls. Return the original result and allow exceptions to propagate unless changing those behaviors is the explicit purpose.

The wrapper is a new function, so metadata such as `__name__`, documentation, annotations, and the `__wrapped__` link would otherwise describe the wrapper. `functools.wraps(original)` copies the appropriate metadata and makes introspection and debugging clearer.

Decorators are strongest for behavior that applies orthogonally to many functions: logging, timing, registration, validation, authorization, or caching. A decorator that secretly changes core meaning can make control flow difficult to follow.

### Example

```python
from functools import wraps

def traced(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print(f"calling {function.__name__}")
        result = function(*args, **kwargs)
        print(f"returned {result!r}")
        return result
    return wrapper

@traced
def add(left, right):
    """Return the sum."""
    return left + right

print(add(2, 5))
print(add.__name__)
```

```text
calling add
returned 7
7
add
```

**How it works.** Decoration rebinds `add` to `wrapper`, which closes over the original function. `wraps` preserves the visible identity of `add`.

### Preserve behavior while adding an operation

```python
from functools import wraps

def require_positive(function):
    @wraps(function)
    def wrapper(value, *args, **kwargs):
        if value <= 0:
            raise ValueError("expected positive value")
        return function(value, *args, **kwargs)
    return wrapper

@require_positive
def divide(value, divisor=2):
    """Divide a positive value."""
    return value / divisor

assert divide(8, divisor=4) == 2
assert divide.__name__ == "divide"
```

Decorator execution occurs while the def statement binds the decorated name. The returned wrapper runs during calls and must forward the arguments and result consistently. `wraps` preserves useful metadata and exposes the wrapped callable; it does not itself implement argument forwarding. Use try/finally if a wrapper has cleanup that must run after an exception.

## Decorator Arguments and Classes

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A decorator written as `@repeat(3)` has two stages. First, `repeat(3)` is called and returns a decorator. Then that decorator receives the function and returns its replacement. The extra nesting represents configuration, decoration, and calling.

Decorators are applied from the bottom upward:

```python
def outer(function):
    print("Apply outer")
    return function

def inner(function):
    print("Apply inner")
    return function

@outer
@inner
def work():
    print("Run work")

work()
```

```text
Apply inner
Apply outer
Run work
```

The inner decorator is applied first, then the outer decorator. This is equivalent to defining work and then assigning `work = outer(inner(work))`. The decorated function's body runs only when work() is called.

A callable object can also act as a decorator when it needs configurable state. A **class decorator** receives a class and returns a class or replacement. The standard `@dataclass` decorator inspects annotations and adds methods. Registration decorators can store classes without replacing them.

Decorating methods requires descriptor behavior to remain intact. Ordinary function wrappers defined correctly work because wrapper functions are descriptors too. Always test instance calls and introspection when decorating methods.

### Examples

```python
from functools import wraps

def repeat(times):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            result = None
            for _ in range(times):
                result = function(*args, **kwargs)
            return result
        return wrapper
    return decorate

@repeat(3)
def announce(message):
    print(message)

announce("Review")
```

```text
Review
Review
Review
```

```python
registry = {}

def register(cls):
    registry[cls.__name__] = cls
    return cls

@register
# Define a new type named Quiz.
class Quiz:
    pass

print(registry["Quiz"] is Quiz)
```

```text
True
```

### Decorator stacking and callable instances

```python
from functools import wraps

def surround(left, right):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            return left + function(*args, **kwargs) + right
        return wrapper
    return decorate

@surround("[", "]")
@surround("<", ">")
def label():
    return "x"

assert label() == "[<x>]"
```

The decoration is equivalent to assigning `label = surround("[", "]")(surround("<", ">")(label))`. Decorator expressions evaluate from top to bottom, with returned decorators applied bottom to top.

```python
class Scale:
    def __init__(self, factor):
        self.factor = factor

    def __call__(self, value):
        return value * self.factor

assert Scale(3)(4) == 12

def announce_class(cls):
    cls.category = "registered"
    return cls

@announce_class
class Example:
    pass

assert Example.category == "registered"
```

A decorator may return any replacement object, including a callable instance. A class decorator receives the class after its body has run, not each instance. When decorating instance methods with callable objects, remember ordinary functions implement descriptor binding; a callable object generally needs its own descriptor support to bind instances automatically.

### A stateful decorator that also works on bound methods

```python
from functools import partial, update_wrapper

class Instrument:
    def __init__(self, operation):
        self.operation = operation
        self.invocations = 0
        update_wrapper(self, operation)

    def __call__(self, *args, **kwargs):
        self.invocations += 1
        return self.operation(*args, **kwargs)

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        return partial(self, instance)

@Instrument
def increment(x):
    return x + 1

class Sensor:
    @Instrument
    def read(self, value):
        return value * 2

assert increment(4) == 5
assert increment.invocations == 1
sensor = Sensor()
assert sensor.read(9) == 18
assert Sensor.read(sensor, 10) == 20
assert Sensor.read.invocations == 2
```

The class instance replaces the original function. Without __get__, the Sensor object would not become the first argument automatically. With __get__, attribute access creates a partially applied callable, binding the receiver while retaining the original shared invocation counter. This counter belongs to the decorated method, not to each individual sensor.

## Quick Review: Common Traps

### Decoration time and call time

**Use.** Put one-time setup in the decorator and per-call work in the wrapper.

**Difference.** The decorator runs when the definition executes. The wrapper runs each time the decorated function is called.

### Returning the wrapper and calling it

**Use.** A decorator normally returns the wrapper function object.

**Difference.** `return wrapper` installs future behavior. `return wrapper()` calls it immediately during decoration.

### Decorator order

**Use.** Read stacked decorators from the function outward, bottom to top.

**Difference.** The bottom decorator receives the original function first.

# Class Design

## Attribute Access and Properties

### Learning goals

- Trace ordinary attribute lookup before adding customization.
- Use a property when access should keep attribute syntax.
- Avoid surprising side effects in getters.

### Key ideas

Good class design begins with an abstraction and a contract, not with special-method tricks. Decide what state must remain valid, what operations callers need, and what details should stay replaceable.

A leading underscore communicates that an attribute is non-public by convention. A **property** presents method-controlled behavior through attribute syntax. It is useful for validation, computed values, or compatibility when an implementation changes. It should still behave like inexpensive attribute access; surprising I/O or major work belongs in an explicitly named method.

Avoid writing getters and setters automatically. Direct attributes are appropriate when every value is valid and no invariant needs protection. Properties are appropriate when the class needs to mediate access. Read-only properties omit a setter.

`__slots__` can declare a fixed set of instance attributes and may reduce per-instance memory, but it changes flexibility and inheritance behavior. Use it for a measured design reason rather than as a default.

### Example

```python
# Define a new type named Percentage.
class Percentage:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if not 0 <= new_value <= 100:
            raise ValueError("percentage must be from 0 to 100")
        self._value = new_value

progress = Percentage(40)
progress.value += 10
print(progress.value)
```

```text
50
```

**How it works.** Initialization and later assignment both pass through the setter, so the invariant is enforced in one place.

### Keep invariants at the public boundary

```python
class Percentage:
    __slots__ = ("_value",)

    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, amount):
        if not 0 <= amount <= 100:
            raise ValueError("percentage out of range")
        self._value = amount

p = Percentage(80)
p.value = 90
assert p.value == 90
```

Properties let clients use attribute syntax while the implementation validates or computes a value. A setter assigns an internal name rather than recursively assigning the property itself. Slots can reduce per-instance memory and restrict extra attributes when no instance dictionary is provided; they are not a security boundary.

```python
class Settings:
    def __init__(self):
        self.language = "Python"

    def __getattr__(self, name):
        if name == "default_timeout":
            return 30
        raise AttributeError(name)

s = Settings()
assert getattr(s, "language") == "Python"
assert s.default_timeout == 30
assert getattr(s, "missing", None) is None
```

`__getattribute__` intercepts ordinary instance attribute lookup; `__getattr__` is a fallback when lookup fails. `__setattr__` intercepts assignment and must delegate carefully to avoid recursion. Descriptors implement attribute access via `__get__`, `__set__`, or `__delete__`; property and method binding exploit this mechanism. Double leading underscores trigger name mangling, not genuine privacy.

## Dataclasses and Protocols

### Learning goals

- Use a dataclass for data-centered classes.
- Describe an interface by supported behavior.
- Distinguish structural compatibility from inheritance.

### Key ideas

`@dataclass` generates common methods for classes whose main job is to hold related data. Annotated fields can participate in `__init__`, `__repr__`, and `__eq__`. Use `field(default_factory=list)` for a fresh mutable default per instance. `frozen=True` prevents ordinary field assignment and can support hashability when all fields are hashable.

A **protocol** describes behavior an object must support. Informal duck typing says that callers care about supported operations rather than ancestry. `typing.Protocol` documents that interface for static analysis. `@runtime_checkable` optionally enables limited runtime `isinstance()` checks based on attribute presence.

An **abstract base class (ABC)** uses inheritance and `@abstractmethod` to prevent instantiation until required methods are implemented. ABCs provide runtime enforcement and can share implementation. Protocols favor structural compatibility without forcing classes into one hierarchy.

Choose the lightest tool that expresses the design. A dataclass is not automatically the right model when invariants and behavior dominate. An ABC is not automatically better than a protocol when independent classes already share the needed behavior.

### Examples

```python
from dataclasses import dataclass, field

@dataclass
# Define a new type named Lesson.
class Lesson:
    title: str
    tags: list[str] = field(default_factory=list)

first = Lesson("Generators")
second = Lesson("Decorators")
# Mutate the existing list by adding one item.
first.tags.append("lazy")
print(first)
print(second)
```

```text
Lesson(title='Generators', tags=['lazy'])
Lesson(title='Decorators', tags=[])
```

```python
from typing import Protocol

# Define a new type named Renderable.
class Renderable(Protocol):
    def render(self) -> str:
        ...

def display(item: Renderable):
    print(item.render())

class Badge:
    def render(self):
        return "ICS 33 badge"

display(Badge())
```

```text
ICS 33 badge
```

**How it works.** `Badge` never inherits from `Renderable`; it satisfies the protocol by providing the required method.

### Design small value objects and behavioral interfaces

```python
from dataclasses import dataclass, field
from typing import Protocol

@dataclass(frozen=True, order=True)
class CourseKey:
    department: str
    number: int

@dataclass
class Plan:
    courses: list[CourseKey] = field(default_factory=list)

class HasTitle(Protocol):
    def title(self) -> str: ...

def display(item: HasTitle) -> str:
    return item.title().upper()

class Book:
    def title(self):
        return "Python"

first, second = Plan(), Plan()
first.courses.append(CourseKey("ICS", 33))
assert not second.courses
assert display(Book()) == "PYTHON"
```

The dataclass automates structural equality and representation; frozen blocks ordinary assignments but does not recursively freeze contained objects. A type annotation is not enforcement at runtime. Protocols express structural compatibility for type checkers; runtime checks require explicit support and have limitations.

### Evolve a class from record to validated abstraction

```python
from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True, kw_only=True)
class Membership:
    member: str
    joined: date

    def __post_init__(self):
        if not self.member.strip():
            raise ValueError("member must be nonempty")

    def years_on(self, day: date) -> int:
        if day < self.joined:
            raise ValueError("day precedes joining")
        years = day.year - self.joined.year
        if (day.month, day.day) < (self.joined.month, self.joined.day):
            years -= 1
        return years

m = Membership(member="Maya", joined=date(2022, 9, 20))
assert m.years_on(date(2026, 9, 19)) == 3
assert m.years_on(date(2026, 9, 20)) == 4
assert m == Membership(member="Maya", joined=date(2022, 9, 20))
assert len({m, Membership(member="Maya", joined=date(2022, 9, 20))}) == 1
```

A namedtuple would provide immutable fields and equality but limited validation/custom construction. A manually written class could provide read-only properties, validation, representation, equality and hash, at the cost of repeated machinery. A frozen dataclass supplies the common value-object mechanics while leaving validation to __post_init__ and domain-specific operations to ordinary methods. Requiring keyword-only constructor arguments makes call sites self-describing.

## Abstract Base Classes

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

An abstract base class is useful when a family of types should share identity, runtime requirements, and possibly implementation. Mark abstract operations with `@abstractmethod`. A subclass may be created, but it cannot be instantiated until all abstract operations have concrete implementations.

An abstract method may still contain reusable code, and a subclass can call it through `super()`. ABCs can also define concrete template methods that call abstract steps. This makes the common algorithm stable while subclasses supply selected details.

Do not use an ABC only to make code “more object-oriented.” It adds coupling to a hierarchy. If a caller only needs one operation and unrelated classes can naturally provide it, a protocol or ordinary duck typing may be simpler.

### Example

```python
from abc import ABC, abstractmethod

# Define a new type named Exporter.
class Exporter(ABC):
    def export(self, value):
        return self.header() + "\n" + self.body(value)

    @abstractmethod
    def header(self):
        raise NotImplementedError

    @abstractmethod
    def body(self, value):
        raise NotImplementedError

class TextExporter(Exporter):
    def header(self):
        return "REPORT"

    def body(self, value):
        return str(value)

print(TextExporter().export(42))
```

```text
REPORT
42
```

**How it works.** The concrete `export()` method fixes the workflow. `TextExporter` supplies both abstract steps, so it can be instantiated.

### Separate mandatory behavior from shared behavior

```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        raise NotImplementedError

    def large(self):
        return self.area() >= 10

class Rectangle(Shape):
    def __init__(self, w, h):
        self.w, self.h = w, h

    def area(self):
        return self.w * self.h

assert Rectangle(3, 4).large()
# Shape() raises TypeError because area is still abstract.
```

The base can declare required operations without implementing them, or give abstract methods bodies that concrete overrides may call via super. An ABC may also register virtual subclasses; registration affects isinstance/issubclass checks but does not install methods or verify all behavior. The collections.abc module offers standard contracts such as Iterable, Iterator, Sequence and Mapping. Use a protocol or duck typing when inheritance would be unnecessarily restrictive.

## Quick Review: Common Traps

### Public attributes and properties

**Use.** Start with a plain attribute when no mediation is needed. Introduce a property when the class must preserve behavior or an invariant.

**Difference.** A property is a descriptor that runs methods through attribute syntax; it is not a separate kind of stored value.

### Mutable defaults in dataclasses

**Use.** Use `default_factory` for lists, dictionaries, and sets.

**Difference.** A factory creates one object per instance. A shared mutable default would couple instances.

### Protocols and abstract base classes

**Use.** Use a protocol for structural “can do” compatibility. Use an ABC when hierarchy membership and runtime enforcement are important.

**Difference.** Protocol conformance can require no inheritance. An ABC establishes an explicit nominal relationship.
