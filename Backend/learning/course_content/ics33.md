# Modules and Namespaces

## Prerequisite Bridge: Read This First

### What ICS 33 assumes

ICS 33 studies how Python works beneath familiar syntax and how those mechanics affect program design. You do not need to know the advanced topics already, but you should recognize variables, functions, lists, dictionaries, classes, exceptions, modules, and loops.

### Five ideas used throughout the course

- **Names refer to objects.** Assignment changes a binding; it does not copy automatically.
- **Objects have behavior.** Their types determine supported operators, methods, iteration, equality, and hashing.
- **Function calls create local state.** Parameters receive arguments and each call gets a new local namespace.
- **Protocols connect syntax to methods.** Operations such as iteration and comparison call special methods behind the scenes.
- **Abstraction hides mechanics selectively.** You should understand enough of the mechanism to predict behavior while designing with a clear public interface.

### How to learn an advanced mechanism

1. Start with ordinary code you already recognize.
2. Trace the hidden steps Python performs.
3. Change one condition and predict how the mechanism responds.
4. Implement the mechanism in a small class or function.
5. Decide when the mechanism improves a real design.

### When you get lost

Write down the objects involved, the current names and their scopes, and the next operation Python must perform. Advanced Python becomes manageable when it is reduced to one lookup, call, or protocol step at a time.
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
# Example: Name Lookup and Scope

rate = 3

# Define make_quote; its body runs when the function is called.
def make_quote(quantity):
    rate = 5
    return quantity * rate

# Display the result so it can be checked.
print(make_quote(4))
print(rate)
```

```text
20
3
```

**How it works.** The call creates a local `rate` binding whose value is 5. It shadows, but does not modify, the module-level `rate`.

```python
# Example: Name Lookup and Scope

# Define make_counter; its body runs when the function is called.
def make_counter():
    count = 0

    # Define next_count; its body runs when the function is called.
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

```python
# Example: Imports and Module Loading

# prices.py
TAX_RATE = 0.08

# Define total; its body runs when the function is called.
def total(subtotal):
    return subtotal * (1 + TAX_RATE)

if __name__ == "__main__":
    # Display the result so it can be checked.
    print(total(10))
```

```python
# Example: Imports and Module Loading

# receipt.py
import prices

# Display the result so it can be checked.
print(round(prices.total(25), 2))
```

```text
27.0
```

**How it works.** Importing `prices` executes its definitions and binds the module object in `receipt.py`. The guarded demonstration does not run because `prices.__name__` is `"prices"`, not `"__main__"`.

## Quick Review: Common Traps

### Objects and names

**Use.** Think of assignment as attaching a name to an object, especially when lists or dictionaries are shared.

**Difference.** Rebinding a name changes that one binding. Mutating an object changes the object seen through every alias.

```python
# Example: Objects and names

first = [1, 2]
second = first
# Mutate the existing list by adding one item.
first.append(3)
first = [9]
# Display the result so it can be checked.
print(first, second)
```

```text
[9] [1, 2, 3]
```

### Importing a module and importing a name

**Use.** Prefer `import statistics` when origin and namespace clarity matter.

**Difference.** `import statistics` binds a module. `from statistics import mean` binds the function directly.

```python
# Example: Importing a module and importing a name

import statistics
from statistics import mean

# Display the result so it can be checked.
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
# Example: Classes and Objects

# Define a new type named StudyGroup.
class StudyGroup:
    school = "UCI"

    # Define __init__; its body runs when the function is called.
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
# Example: Function Parameters

# Define describe; its body runs when the function is called.
def describe(course, units=4, *, online=False):
    mode = "online" if online else "in person"
    return f"{course}: {units} units, {mode}"

options = {"units": 4, "online": True}
# Display the result so it can be checked.
print(describe("ICS 33", **options))
```

```text
ICS 33: 4 units, online
```

**How it works.** Dictionary unpacking matches the keys to parameter names. `online` must be named because it follows `*`.

```python
# Example: Function Parameters

# Define collect; its body runs when the function is called.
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
# Example: Context Managers

from contextlib import contextmanager

@contextmanager
# Define announced; its body runs when the function is called.
def announced(label):
    # Display the result so it can be checked.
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

## Quick Review: Common Traps

### Class attributes and instance attributes

**Use.** Store shared constants on the class and per-object mutable state on the instance.

**Difference.** A class attribute is found through the class. An instance attribute can shadow it for one object.

```python
# Example: Class attributes and instance attributes

# Define a new type named Item.
class Item:
    category = "general"

x, y = Item(), Item()
x.category = "book"
# Display the result so it can be checked.
print(x.category, y.category)
```

```text
book general
```

### Packing and unpacking

**Use.** Unpack an existing collection into a call; pack an unknown number of received arguments in a definition.

**Difference.** `f(*values)` spreads values out. `def f(*values)` gathers values into a tuple.

```python
# Example: Packing and unpacking

# Define total; its body runs when the function is called.
def total(*values):
    return sum(values)

numbers = [2, 3, 4]
# Display the result so it can be checked.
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
# Example: Growth Rates

# Define contains_duplicate; its body runs when the function is called.
def contains_duplicate(values):
    seen = set()
    # Repeat the indented body for the values or condition below.
    for value in values:
        if value in seen:
            return True
        seen.add(value)
    return False
```

**Complexity.** With ordinary set behavior, each membership check and insertion is average `O(1)`. At most `n` values are visited, so time is average `O(n)` and extra memory is `O(n)`. Early return improves some actual runs but does not change the worst-case category.

```python
# Example: Growth Rates

# Define all_pairs; its body runs when the function is called.
def all_pairs(values):
    pairs = []
    # Repeat the indented body for the values or condition below.
    for left in values:
        for right in values:
            pairs.append((left, right))
    return pairs
```

**Complexity.** There are `n × n` iterations and `n²` stored pairs, so both time and result memory are `O(n²)`.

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
# Example: Linear and Binary Search

# Define linear_search; its body runs when the function is called.
def linear_search(values, key):
    # Repeat the indented body for the values or condition below.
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
# Example: Linear and Binary Search

# Define binary_search; its body runs when the function is called.
def binary_search(values, key):
    low = 0
    high = len(values)

    # Repeat the indented body for the values or condition below.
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

A **primary key** uniquely identifies a row. A **foreign key** stores the primary key of a related row, representing a relationship without duplicating the related data. Normalized designs separate distinct entities, such as students and courses, then use a junction table for a many-to-many enrollment relationship.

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
# Example: SQL from Python

import sqlite3

connection = sqlite3.connect(":memory:")
connection.execute(
    "CREATE TABLE course(code TEXT PRIMARY KEY, title TEXT NOT NULL)"
)

# Enter the context; cleanup is guaranteed when this block ends.
with connection:
    connection.execute(
        "INSERT INTO course(code, title) VALUES (?, ?)",
        ("ICS 33", "Intermediate Programming"),
    )

row = connection.execute(
    "SELECT title FROM course WHERE code = ?", ("ICS 33",)
).fetchone()
# Display the result so it can be checked.
print(row[0])
connection.close()
```

```text
Intermediate Programming
```

**How it works.** The one-item parameter tuple needs its comma. The transaction context commits the insertion after the block finishes normally.

## Quick Review: Common Traps

### Primary keys and foreign keys

**Use.** Use a primary key to identify one row and a foreign key to refer to that row from another table.

**Difference.** A primary key is unique in its own table. A foreign key may repeat because many rows may refer to the same parent.

### SQL text and query parameters

**Use.** Put SQL structure in the SQL string and runtime values in the parameter sequence.

**Difference.** A parameter is data, not a fragment of SQL syntax.

```python
# Example: SQL text and query parameters

code = "ICS 33"
cursor = connection.execute("SELECT title FROM course WHERE code = ?", (code,))
```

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
# Example: Comprehensions

scores = [82, 59, 91, 82]
passing = [score for score in scores if score >= 60]
labels = ["pass" if score >= 60 else "retry" for score in scores]
unique_passing = {score for score in scores if score >= 60}

# Display the result so it can be checked.
print(passing)
# Display the result so it can be checked.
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
# Example: Comprehensions

courses = [("ICS 33", 4), ("ICS 45C", 4)]
units_by_code = {code: units for code, units in courses}
# Display the result so it can be checked.
print(units_by_code["ICS 33"])
```

```text
4
```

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
# Example: Iterables and Iterators

# Define a new type named Countdown.
class Countdown:
    # Define __init__; its body runs when the function is called.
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

## Quick Review: Common Traps

### Filtering and conditional expressions

**Use.** Filter to omit inputs; use a conditional expression to produce an output for every input.

**Difference.** The location of `if` changes the meaning.

```python
# Example: Filtering and conditional expressions

values = [-2, 0, 3]
# Display the result so it can be checked.
print([x for x in values if x > 0])
# Display the result so it can be checked.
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
# Example: Yield and Generator Expressions

# Define squares; its body runs when the function is called.
def squares(limit):
    # Display the result so it can be checked.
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
# Example: Yield and Generator Expressions

total = sum(number * number for number in range(5))
# Display the result so it can be checked.
print(total)
```

```text
30
```

**How it works.** `sum()` pulls one square at a time, so no list of squares is built.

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
# Example: Combining Generators

from itertools import islice

# Define integers; its body runs when the function is called.
def integers(start=0):
    # Repeat the indented body for the values or condition below.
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
# Example: Combining Generators

# Define flatten; its body runs when the function is called.
def flatten(groups):
    # Repeat the indented body for the values or condition below.
    for group in groups:
        yield from group

print(list(flatten([[1, 2], [], [3]])))
```

```text
[1, 2, 3]
```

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
# Example: Special Methods and Hashing

# Define a new type named Course.
class Course:
    # Define __init__; its body runs when the function is called.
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
# Example: Inheritance and Method Resolution

# Define a new type named Notifier.
class Notifier:
    # Define send; its body runs when the function is called.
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
# Example: Inheritance and Method Resolution

# Define a new type named Queue.
class Queue:
    # Define __init__; its body runs when the function is called.
    def __init__(self):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        return self._items.pop(0)
```

**How it works.** This queue uses composition instead of inheriting from `list`, so callers cannot accidentally use unrelated list operations as part of the queue interface.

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
# Example: Recursive Calls and Runtime

# Define nested_sum; its body runs when the function is called.
def nested_sum(value):
    if not isinstance(value, list):
        return value
    return sum(nested_sum(element) for element in value)

# Display the result so it can be checked.
print(nested_sum([1, [2, [3]], 4]))
```

```text
10
```

**How it works.** A number is a base case. A list recursively sums each contained value. Recursion follows nesting depth, which is the part of this structure that is not known beforehand.

```python
# Example: Recursive Calls and Runtime

# Define factorial; its body runs when the function is called.
def factorial(n):
    if n < 0:
        raise ValueError("n must be nonnegative")
    if n == 0:
        return 1
    return n * factorial(n - 1)

# Display the result so it can be checked.
print(factorial(5))
```

```text
120
```

**How it works.** Calls descend to `factorial(0)`. Multiplications occur as results return: `1`, `1`, `2`, `6`, `24`, `120`.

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
# Example: Memoization

from functools import cache

@cache
# Define fibonacci; its body runs when the function is called.
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

# Display the result so it can be checked.
print(fibonacci(35))
print(fibonacci.cache_info())
```

```text
9227465
CacheInfo(hits=33, misses=36, maxsize=None, currsize=36)
```

**How it works.** Only inputs 0 through 35 are computed. Later requests for those inputs return their stored values.

```python
# Example: Memoization

# Define fibonacci_iterative; its body runs when the function is called.
def fibonacci_iterative(n):
    previous, current = 0, 1
    # Repeat the indented body for the values or condition below.
    for _ in range(n):
        previous, current = current, previous + current
    return previous
```

**Complexity.** This version uses `O(n)` time and `O(1)` extra memory.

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
# Example: Lambdas and Higher-Order Functions

courses = [
    {"code": "ICS 45C", "units": 4},
    {"code": "ICS 33", "units": 4},
]

ordered = sorted(courses, key=lambda course: course["code"])
# Display the result so it can be checked.
print([course["code"] for course in ordered])
```

```text
['ICS 33', 'ICS 45C']
```

```python
# Example: Lambdas and Higher-Order Functions

# Define multiplier; its body runs when the function is called.
def multiplier(factor):
    # Define multiply; its body runs when the function is called.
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
# Example: Partial Application

from functools import partial

# Define total; its body runs when the function is called.
def total(price, quantity, *, tax_rate):
    return price * quantity * (1 + tax_rate)

california_total = partial(total, tax_rate=0.0725)
one_book = partial(california_total, 20)

# Display the result so it can be checked.
print(round(one_book(3), 2))
```

```text
64.35
```

**How it works.** The first partial fixes the tax rate. The second fixes the price. The final call supplies only the quantity.

```python
# Example: Partial Application

# Define compose; its body runs when the function is called.
def compose(outer, inner):
    return lambda value: outer(inner(value))

clean_length = compose(len, str.strip)
# Display the result so it can be checked.
print(clean_length("  ICS 33  "))
```

```text
6
```

## Quick Review: Common Traps

### Calling a function and passing a function

**Use.** Pass `key=str.lower` when another function should call it later.

**Difference.** `str.lower` is a function descriptor; `text.lower()` calls it now and produces a string.

### Lambda and def

**Use.** Use a lambda for one short local expression. Use `def` for nontrivial named behavior.

**Difference.** A lambda is still a function, but its body is limited to one expression.

### Late binding in closures

```python
# Example: Late binding in closures

functions = [lambda x, factor=factor: x * factor for factor in range(3)]
# Display the result so it can be checked.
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
# Example: Wrapping Functions

from functools import wraps

# Define traced; its body runs when the function is called.
def traced(function):
    @wraps(function)
    # Define wrapper; its body runs when the function is called.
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

## Decorator Arguments and Classes

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A decorator written as `@repeat(3)` has two stages. First, `repeat(3)` is called and returns a decorator. Then that decorator receives the function and returns its replacement. The extra nesting represents configuration, decoration, and calling.

Decorators are applied from the bottom upward:

```python
# Example: Decorator Arguments and Classes

@outer
@inner
# Define work; its body runs when the function is called.
def work():
    ...
```

is equivalent to `work = outer(inner(work))`.

A callable object can also act as a decorator when it needs configurable state. A **class decorator** receives a class and returns a class or replacement. The standard `@dataclass` decorator inspects annotations and adds methods. Registration decorators can store classes without replacing them.

Decorating methods requires descriptor behavior to remain intact. Ordinary function wrappers defined correctly work because wrapper functions are descriptors too. Always test instance calls and introspection when decorating methods.

### Examples

```python
# Example: Decorator Arguments and Classes

from functools import wraps

# Define repeat; its body runs when the function is called.
def repeat(times):
    # Define decorate; its body runs when the function is called.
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
# Example: Decorator Arguments and Classes

registry = {}

# Define register; its body runs when the function is called.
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
# Example: Attribute Access and Properties

# Define a new type named Percentage.
class Percentage:
    # Define __init__; its body runs when the function is called.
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
# Example: Dataclasses and Protocols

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
# Example: Dataclasses and Protocols

from typing import Protocol

# Define a new type named Renderable.
class Renderable(Protocol):
    # Define render; its body runs when the function is called.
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
# Example: Abstract Base Classes

from abc import ABC, abstractmethod

# Define a new type named Exporter.
class Exporter(ABC):
    # Define export; its body runs when the function is called.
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
