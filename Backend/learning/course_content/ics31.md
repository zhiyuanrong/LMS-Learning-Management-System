# Python Fundamentals

## Course Roadmap: Start Here

### Who this course is for

This course starts from zero. You do not need previous programming experience. Each lesson introduces vocabulary before using it and builds programs one small step at a time.

### How to study each concept

1. Read the definition and say it in your own words.
2. Trace the example by hand before running it.
3. Run the example and compare the result with your prediction.
4. Change one value or one line and predict the new result.
5. Complete the quick review before moving to the next lesson.

### The first mental model

- Python executes a script from top to bottom unless control-flow statements change the order.
- An expression produces a value.
- A variable is a name that refers to a value.
- A function packages reusable instructions.
- An error message is information about where Python could not continue.

### When an example feels difficult

Do not copy the entire example at once. Run the first line, inspect the variables, and then add one line at a time. The goal is to understand what Python does after each line—not merely to obtain the final output.
## Getting Started with Python

### Learning goals

- Run Python interactively and from a saved script.
- Distinguish source code, output, and an error message.
- Explain what Python does with one line of code.

### Key ideas

**Machine code** contains instructions a CPU can execute. **Assembly** gives those instructions readable names. A **high-level language** such as Python lets you express an operation like adding two values without managing CPU registers. A **compiler** translates code before execution. Python is commonly run through an **interpreter**, and CPython translates source to bytecode internally.

Use the **interactive shell** to try one expression at a time. The shell displays the value of a bare expression. In a **script**, use print() when you want a visible result. Start the interactive shell with `python3` or open IDLE. Save this example in `hello.py`.

### Examples

Save a one-line greeting in `hello.py` to see how a script runs from the terminal.

```python
# Example: Getting Started with Python

# Display the result so it can be checked.
print("Hello, Python!")
```

```text
Hello, Python!
```

**How it works.** Python evaluates the string and passes it to `print()`, which displays one line.

From the directory containing the file, run it in your terminal.

```bash
# Example: Getting Started with Python

python3 hello.py
```

```text
Hello, Python!
```

**How it works.** Run this command in your terminal from the folder containing `hello.py`. Python executes the saved file.

## Expressions and Operators

### Learning goals

- Identify the value and type produced by an expression.
- Apply precedence and parentheses correctly.
- Choose between `/`, `//`, and `%`.

### Key ideas

An **expression** evaluates to a value. Python evaluates **parentheses** first, then **exponentiation**, then multiplication and division operations, then addition and subtraction. Operations at the multiplication level associate left to right. Exponentiation groups from the right. Unary minus applies after a power on its right, so -2 ** 2 is -4.

- **Division.** `/` gives true division. `//` floors, so `-7 // 3` gives `-3`.
- **Remainder.** `17 % 5` gives `2`, since `17 = 3 * 5 + 2`.
- **Power.** `2 ** 3` gives `8`. Read `2 ** 3 ** 2` as `2 ** (3 ** 2)`.

### Examples

```python
# Example: Expressions and Operators

# Display the result so it can be checked.
print(2 + 3 * 4)
# Display the result so it can be checked.
print((2 + 3) * 4)
print(17 / 5)
print(17 // 5, 17 % 5)
print(2 ** 3 ** 2)
```

```text
14
20
3.4
3 2
512
```

**How it works.** Multiplication runs before addition on line 1. Parentheses make addition run first on line 2. The last line evaluates the inner power first.

```python
# Example: Expressions and Operators

dumplings = 17
people = 5
# Display the result so it can be checked.
print(dumplings // people, "each")
# Display the result so it can be checked.
print(dumplings % people, "left over")
```

```text
3 each
2 left over
```

**How it works.** Floor division counts complete portions. The remainder is what is left after those portions are served.

## Boolean Expressions

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

**Comparisons** (<, <=, >, >=, ==, !=) produce True or False. Combine comparisons with not, and, and or. On **Boolean operands**, and requires both, or requires at least one, and not reverses the value. Python uses **short-circuit evaluation**. It stops evaluating `and` or `or` as soon as the outcome is known. Comparisons bind more tightly than not, followed by and and then or.

### Example

A picnic goes ahead if the temperature is comfortable and there is no wind. A second check shows how a Boolean condition can guard an empty list.

```python
# Example: Boolean Expressions

temperature = 72
is_windy = False
# Display the result so it can be checked.
print(65 <= temperature <= 80 and not is_windy)

items = []
# Display the result so it can be checked.
print(len(items) > 0 and items[0] == "tea")
```

```text
True
False
```

**How it works.** `72` is inside the range and `not is_windy` is true. For the empty list, the false length check stops `and` before it can read `items[0]`.

Try reversing the two conditions. Reading `items[0]` first raises `IndexError` because the list is empty.

## Variables and Assignment

### Learning goals

- Trace the object a variable refers to after each assignment.
- Distinguish assignment from equality.
- Recognize `NameError` caused by using a name too early.

### Key ideas

**Assignment** evaluates the expression on the right, then binds the name on the left to its result. A later assignment can **rebind** that name. An expression using a name before it is assigned raises **NameError**. Use names such as ticket_count that start with a letter or underscore and can contain digits after the first character. Names are case-sensitive. Reserved words such as for cannot serve as variable names.

### Examples

A box office sells three tickets, then two more. Update the tally and calculate the revenue.

```python
# Example: Variables and Assignment

ticket_count = 3
ticket_count = ticket_count + 2
ticket_price = 12
# Display the result so it can be checked.
print(ticket_count * ticket_price)
```

```text
60
```

**How it works.** The right side reads the old count, adds 2, and stores 5 under the same name. That makes the final calculation `5 * 12`.

```python
# Example: Variables and Assignment

balance = 20
original_balance = balance
balance += 5
# Display the result so it can be checked.
print(original_balance, balance)
```

```text
20 25
```

**How it works.** Adding 5 rebinds `balance`. The earlier name still refers to the number 20.

## Strings and Indexing

### Learning goals

- Read characters by positive and negative indexes.
- Use slices without exceeding valid boundaries.
- Remember that strings cannot be mutated.

### Key ideas

A string is an **immutable sequence** of characters. Use matching single or double quotes. Use + to concatenate, * to repeat, in to check for a substring, and len() to count characters. Strings compare **lexicographically**, so the first differing character determines the ordering.

The first character has **index 0**. **Index -1** means the last character. Indexing outside the sequence raises **IndexError**. A string indexed at one position produces a one-character string.

### Examples

Use `Irvine` to practice reading letters by position, then try extracting the number from a boarding gate.

```python
# Example: Strings and Indexing

label = "Irvine"
# Display the result so it can be checked.
print(label[0], label[-1], len(label))
# Display the result so it can be checked.
print("vine" in label)
print("Go " + label + "!" * 2)
```

```text
I e 6
True
Go Irvine!!
```

**How it works.** `label[0]` reads `I`, `label[-1]` reads `e`, and `in` finds the letters `vine` together. Multiplication repeats the exclamation mark before the pieces join.

```python
# Example: Strings and Indexing

gate = "B12"
# Display the result so it can be checked.
print(gate[-2:])

try:
    # Display the result so it can be checked.
    print(gate[3])
except IndexError:
    print("IndexError: index 3 is outside a three-character string.")
```

```text
12
IndexError: index 3 is outside a three-character string.
```

**How it works.** The last two characters are the gate number. The valid nonnegative indices are 0 to 2. The error handler reports the out-of-range index.

## Lists and List Methods

### Learning goals

- Mutate a list deliberately.
- Distinguish methods that return a value from methods that modify in place.
- Predict the result of indexing, membership, and list operations.

### Key ideas

A list is an ordered, **mutable sequence**. It can hold items of different types, duplicate values, or other lists. Use indexing to read or replace items. Membership checks for a whole item. + combines lists and * repeats their elements. len(), min(), max(), and sum() work on appropriate lists of values.

- **Add or remove.** `append()` adds one item. `remove()` deletes the first equal item. `pop()` removes and returns an item.
- **Look up.** `count()` counts matches. `index()` returns the position of the first match.
- **Reorder.** `sort()` and `reverse()` change the list in place and return `None`.

### Examples

A shopper updates a list of prices as they compare stores. Watch what happens to the list after each change.

```python
# Example: Lists and List Methods

prices = [12, 8, 12]
prices[0] = 10
# Mutate the existing list by adding one item.
prices.append(9)
prices.remove(12)
prices.sort()
# Display the result so it can be checked.
print(prices, sum(prices))
print(prices.pop())
print(prices.index(9))
```

```text
[8, 9, 10] 27
10
1
```

**How it works.** After replacing the first price, the code adds 9 and removes the remaining 12. Sorting gives `[8, 9, 10]`. Popping removes 10 and leaves 9 at index 1.

```python
# Example: Lists and List Methods

waitlist = ["Mina", "Eli", "Ada"]
result = waitlist.sort()
# Display the result so it can be checked.
print(waitlist)
# Display the result so it can be checked.
print(result)
```

```text
['Ada', 'Eli', 'Mina']
None
```

**How it works.** `sort()` changes the original list and returns `None`. Keep using `waitlist` after sorting.

## Splitting Text, Reading Input, and Importing Modules

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

**Tokenizing** means splitting text into pieces with a meaning to your program. split() with no argument separates text on runs of whitespace. Passing a **delimiter** such as "," splits at that exact character and can produce empty tokens. strip() removes whitespace from both ends. lstrip() and rstrip() apply at one end.

input() waits for a line and returns a string. Import a module before using functions that the core language does not provide.

### Example

Break a campus address into its fields, then use an imported function to calculate a square root.

```python
# Example: Splitting Text, Reading Input, and Importing Modules

import math

entry = "  Irvine, UCI, ICS 31 "
# Display the result so it can be checked.
print(entry.strip().split(", "))
# Display the result so it can be checked.
print(math.sqrt(49))

# Try interactively:
# name = input("What is your name? ").strip()
# print("Hello, " + name)
```

```text
['Irvine', 'UCI', 'ICS 31']
7.0
```

**How it works.** `strip()` trims the outside whitespace and `split(", ")` separates the address fields. `import math` gives the script access to `math.sqrt()`.

## Quick Review: Common Traps

### Mutable and immutable

**Use.** Pick a list for a grocery list you’ll edit. Pick a string for one piece of text, such as an item name.

**Difference.** A **mutable** object can change in place. An **immutable** object keeps its value. A string method returns a new string you can save.

```python
# Example: Mutable and immutable

items = ["tea"]
# Mutate the existing list by adding one item.
items.append("milk")
name = "tea"
upper_name = name.upper()
# Display the result so it can be checked.
print(items)
print(name, upper_name)
```

```text
['tea', 'milk']
tea TEA
```

### Division, floor division, and remainder

**Use.** Use `/` to calculate each person’s share, `//` to count full portions, and `%` to count what’s left.

**Difference.** True division keeps the fractional part. Floor division rounds the quotient down. The remainder is what remains after subtracting the divisor times that floored quotient.

```python
# Example: Division, floor division, and remainder

# Display the result so it can be checked.
print(17 / 5, 17 // 5, 17 % 5)
# Display the result so it can be checked.
print(-7 // 3, -7 % 3)
```

```text
3.4 3 2
-3 2
```

### Assignment and equality

**Use.** Use `=` to save a result and `==` to check whether two values are equal.

**Difference.** **Assignment** binds a name to a value. An **equality comparison** returns `True` or `False`.

```python
# Example: Assignment and equality

seats = 4
# Display the result so it can be checked.
print(seats == 5)
seats = 5
# Display the result so it can be checked.
print(seats == 5)
```

```text
False
True
```

### In-place sorting and a sorted copy

**Use.** Use `items.sort()` when you want to reorder the existing list. Use `sorted(items)` when you also need the original order.

**Difference.** **In-place sorting** changes the list and returns `None`. `sorted()` returns a new sorted list.

```python
# Example: In-place sorting and a sorted copy

prices = [8, 3, 5]
# Display the result so it can be checked.
print(sorted(prices), prices)
result = prices.sort()
# Display the result so it can be checked.
print(prices, result)
```

```text
[3, 5, 8] [8, 3, 5]
[3, 5, 8] None
```

# Loops, Data Types, and Conditionals

## Introduction to Loops

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A for loop visits each item of an **iterable**. With a string, the loop variable receives one character at a time. With a list, it receives each item. The **indented body** runs once per item. range(stop), range(start, stop), and range(start, stop, step) generate integers up to the **exclusive stop**. A negative step counts down.

### Example

Loop over the letters in `UCI`, then count backward from five, announcing every other number.

```python
# Example: Introduction to Loops

# Repeat the indented body for the values or condition below.
for letter in "UCI":
    # Display the result so it can be checked.
    print(letter)

for number in range(5, 0, -2):
    print(number)
```

```text
U
C
I
5
3
1
```

**How it works.** The first loop visits the letters U, C, and I. The second starts at 5 and subtracts 2 each time. It stops before crossing 0, so it prints 5, 3, and 1.

## Numbers and Booleans

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Every Python value is an object with a **type**. int represents **whole numbers**, float approximates real numbers, and bool represents True and False. Complex numbers use j for the imaginary part. Many operators work across numeric types. True division produces a float for real integer inputs. **Floating-point values** can round, so exact equality can surprise you.

### Example

```python
# Example: Numbers and Booleans

# Display the result so it can be checked.
print(type(3), type(3.0), type(True))
# Display the result so it can be checked.
print(3 + 2.5)
print((2 + 3j) + (1 - 3j))
print(0.1 + 0.2)
```

```text
<class 'int'> <class 'float'> <class 'bool'>
5.5
(3+0j)
0.30000000000000004
```

**How it works.** `type()` reports each value’s class. Adding an integer to a float produces a float in this example. The last result shows that some decimals have approximate binary representations.

## Type Conversion

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

**Constructors** such as int(), float(), str(), bool(), and list() create or convert values. int() **truncates** a float toward zero and accepts a string containing an integer. float() can parse a decimal string. A conversion such as int("3.5") raises **ValueError**. The numeric expression 3 + 0.5 handles conversion implicitly. String arithmetic requires compatible operand types.

### Examples

A parking kiosk receives the number of hours as text. Convert a whole-number entry, then see what changes when the driver enters a fraction.

```python
# Example: Type Conversion

raw_hours = " 8 "
hours = int(raw_hours)
# Display the result so it can be checked.
print(hours + 1)
# Display the result so it can be checked.
print(int(-3.9))
print(str(hours) + " h")
print(bool(""))
```

```text
9
-3
8 h
False
```

**How it works.** `int(raw_hours)` reads the number 8 and ignores the surrounding whitespace. `str(hours)` converts it back to text for a label. A blank string is false when converted to `bool`.

```python
# Example: Type Conversion

text = "2.5"

try:
    # Display the result so it can be checked.
    print(int(text))
except ValueError:
    # Display the result so it can be checked.
    print("Read a decimal with float():", float(text))
```

```text
Read a decimal with float(): 2.5
```

**How it works.** `int()` expects an integer string. `float()` can read a string with a decimal point.

## Strings and Type Checking

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

type() reveals the class of an object. A class describes the operations its instances support. **dot notation** calls a method associated with an object. For example, count() is a string method and append() is a list method. Built-in functions such as len() accept more than one kind of object.

The **standard library** extends the core language. math provides functions such as sqrt(), cos(), and log(), and constants such as pi. help() is useful in an interactive shell when you know the module or type you want to explore.

### Example

Check the type of a course code, count a letter in it, and try a few functions from the standard library.

```python
# Example: Strings and Type Checking

import math

course_code = "ICS 31"
# Display the result so it can be checked.
print(type(course_code) is str)
# Display the result so it can be checked.
print(course_code.count("I"))
print(math.sqrt(25), math.cos(0))
print(math.log(8, 2), math.pi)
```

```text
True
1
5.0 1.0
3.0 3.141592653589793
```

**How it works.** `type(course_code) is str` verifies the exact type, and `count("I")` counts one occurrence. The remaining calls use functions and constants from `math`.

## Printing and Conditionals

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

In a script, statements typically run top to bottom. print() displays the objects it receives. input() returns text even when the user types digits, so convert a numeric response before comparing it with numeric values.

An if statement runs its **indented suite** when its **condition is true**. An else suite runs when the condition is false. **Matching indentation** groups statements, and the colon marks the start of a suite. A statement dedented to the original level runs after the branch.

### Examples

A restaurant chooses a table based on the number of guests. Then use a one-way condition to decide whether to bring a jacket.

```python
# Example: Printing and Conditionals

response = "12"  # To prompt instead, use input("How many seats? ").
seats = int(response)
# Display the result so it can be checked.
print("Requested seats:", seats)

if seats > 10:
    # Display the result so it can be checked.
    print("Reserve a large table.")
else:
    print("Reserve a standard table.")
print("Request recorded.")
```

```text
Requested seats: 12
Reserve a large table.
Request recorded.
```

**How it works.** The string `"12"` becomes the number 12. Since 12 is greater than 10, only the first branch runs. The final line is outside both branches, so it always prints.

```python
# Example: Printing and Conditionals

temperature = 68
if temperature < 60:
    # Display the result so it can be checked.
    print("Bring a jacket.")
# Display the result so it can be checked.
print("Ready to leave.")
```

```text
Ready to leave.
```

**How it works.** The one-way condition is false, so Python skips the indented line and still prints the dedented line.

## Quick Review: Common Traps

### Looping over values and indices

**Use.** Loop over values to read them. Loop over indices when you need to replace particular list entries.

**Difference.** Reassigning a **loop variable** changes its binding. Assigning to `prices[index]` replaces an item in the original list.

```python
# Example: Looping over values and indices

prices = [4, 7]
# Repeat the indented body for the values or condition below.
for price in prices:
    price += 1
# Display the result so it can be checked.
print(prices)

for index in range(len(prices)):
    prices[index] += 1
print(prices)
```

```text
[4, 7]
[5, 8]
```

### Included start and excluded stop

**Use.** To visit seats 1 through 3, write `range(1, 4)`.

**Difference.** A range includes its **start** when the range is nonempty. It excludes its **stop**.

```python
# Example: Included start and excluded stop

# Display the result so it can be checked.
print(list(range(1, 4)))
# Display the result so it can be checked.
print(list(range(3, 0, -1)))
```

```text
[1, 2, 3]
[3, 2, 1]
```

### Input as text and input as a number

**Use.** Keep an ID such as `"007"` as text to preserve its zeros. Convert a quantity to an integer before doing arithmetic.

**Difference.** `input()` returns a **string**. With strings, `+` joins text. With integers, it adds numbers.

```python
# Example: Input as text and input as a number

reply = "007"  # Simulates what input() reads.
# Display the result so it can be checked.
print(reply + "1")
# Display the result so it can be checked.
print(int(reply) + 1)
```

```text
0071
8
```

### Code inside and after an if block

**Use.** Indent a message that should appear only when the condition is true. Dedent a message that should appear every time.

**Difference.** Python uses **indentation** to decide which statements belong to a branch.

```python
# Example: Code inside and after an if block

if 2 > 3:
    # Display the result so it can be checked.
    print("Large table needed.")
# Display the result so it can be checked.
print("Request received.")
```

```text
Request received.
```

# Functions, Tuples, and Control Flow

## Defining and Calling Functions

### Learning goals

- Separate a function definition from a function call.
- Trace arguments into parameters.
- Distinguish `return` from `print`.

### Key ideas

A `def` statement defines a function. The indented body runs when you call it.

- **Parameter vs. argument.** A parameter is a name in the definition. An argument is a value supplied by a call.
- **Return vs. print.** `return` sends a value to the caller and ends the call. `print()` displays a value. A function without an explicit return value produces `None`.

**Positional arguments** bind by order. **Keyword arguments** bind by name. A parameter with a **default** may be omitted. A **docstring** is the first string literal in a function body and is visible through help(). Use comments for details that help someone maintain the implementation.

### Examples

A checkout calculator assumes one item unless the buyer enters a quantity. A second function returns how many cookie trays to prepare.

```python
# Example: Defining and Calling Functions

# Define total_price; its body runs when the function is called.
def total_price(price, quantity=1, tax_rate=0.08):
    """Return the price of quantity items including sales tax."""
    subtotal = price * quantity
    return subtotal * (1 + tax_rate)

amount = total_price(10, quantity=2)
# Display the result so it can be checked.
print(round(amount, 2))
print(total_price(10))
```

```text
21.6
10.8
```

**How it works.** `price` gets 10 by position. The first call overrides `quantity` with 2 and uses the default tax rate, giving 21.60. The second call uses the defaults for both quantity and tax.

```python
# Example: Defining and Calling Functions

# Define trays_needed; its body runs when the function is called.
def trays_needed(cookies):
    return (cookies + 11) // 12

trays = trays_needed(25)
# Display the result so it can be checked.
print(trays, "trays")
```

```text
3 trays
```

**How it works.** After adding 11, floor division rounds the number of trays up. The function returns 3 and the caller decides how to display it.

## Tuples and Named Tuples

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A **tuple** groups related values in a fixed order. Index, slice, **unpack**, or measure it with len(). Tuple items cannot be replaced. A comma creates a one-item tuple, as in ("UCI",). Tuples compare **lexicographically**. Python 3 uses comparison operators in place of the older cmp() built-in.

Use a list of tuples for many records. sort(key=...) sorts the list in place by a chosen part of the record. collections.namedtuple() creates a **tuple subclass** whose fields have meaningful names and can still be accessed by index.

### Example

A library catalog stores a title and year together. Sort the records so the oldest book appears first.

```python
# Example: Tuples and Named Tuples

from collections import namedtuple

Book = namedtuple("Book", ["title", "year"])
books = [Book("River", 2024), Book("Forest", 2020)]
books.sort(key=lambda book: book.year)
title, year = books[0]
# Display the result so it can be checked.
print(title, year)
# Display the result so it can be checked.
print(books[0].title)
```

```text
Forest 2020
Forest
```

**How it works.** The sort key reads the year from each record. `Forest` comes first because 2020 is earlier than 2024. You can unpack both fields or read just `.title`.

## Passing Arguments

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Assignment binds names to objects. Two names can refer to the same list, so a **mutation** through one name is visible through the other. **Rebinding** one name does not change the other. Strings, numbers, and tuples are immutable. A tuple can still contain a mutable object, such as a list.

A call binds each parameter to the supplied object. Rebinding a parameter affects its local name. Mutating a shared list affects the object the caller can see. Use a copy when you need an independent outer list. A **shallow copy** still shares any inner mutable objects. Use **parallel assignment** to swap bindings after Python evaluates both values on the right.

### Examples

Two housemates share one grocery list. See how an edit made through one name affects the other, then compare that with changing a number inside a function.

```python
# Example: Passing Arguments

# Define swap_ends; its body runs when the function is called.
def swap_ends(values):
    if len(values) >= 2:
        values[0], values[-1] = values[-1], values[0]

original = [10, 20, 30]
alias = original
swap_ends(alias)
# Display the result so it can be checked.
print(original)
alias = original[:]
alias.append(40)
print(original)
```

```text
[30, 20, 10]
[30, 20, 10]
```

**How it works.** `alias` first refers to the original list, so swapping through it changes `original`. The slice then creates a new outer list, so adding 40 to that copy leaves `original` alone.

```python
# Example: Passing Arguments

# Define put_on_sale; its body runs when the function is called.
def put_on_sale(price):
    price = price - 5
    return price

original_price = 30
# Display the result so it can be checked.
print(put_on_sale(original_price))
print(original_price)
```

```text
25
30
```

**How it works.** The local parameter is rebound to 25. The caller’s name remains bound to 30.

## Multiway Conditionals

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

In an if / elif / else chain, Python tests conditions from top to bottom and runs the **first matching suite**. **Independent if statements** can all run. If a broader condition would also catch a narrower case, put the narrower one first. A range of values can also be partitioned with explicit lower and upper bounds.

### Example

A water-temperature checker assigns one label per reading. The readings near the boundaries show which branch wins.

```python
# Example: Multiway Conditionals

# Define water_temperature; its body runs when the function is called.
def water_temperature(temp):
    if temp >= 90:
        return "hot"
    elif temp >= 60:
        return "warm"
    else:
        return "cool"

# Repeat the indented body for the values or condition below.
for temp in [59, 60, 89, 90]:
    print(temp, water_temperature(temp))
```

```text
59 cool
60 warm
89 warm
90 hot
```

**How it works.** When `temp` is 90, the first condition succeeds and returns `"hot"`. Putting the warm branch first would capture 90 too because 90 also satisfies `temp >= 60`.

Test threshold values and their neighbors. Consider what happens to 90 if you move the warm case above the hot case.

## Common Loop Patterns

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

- **While loop.** Test the condition before every iteration. Change the state that governs when the loop stops.
- **For loop.** Visit items of a collection or range.
- **Counter.** Record how many times an event occurred.
- **Accumulator.** Build a result such as a sum, product, string, or list.

Choose the **initial accumulator** based on the operation. A sum starts at 0 and a product starts at 1. A minimum search can start with the first item when the collection is nonempty. Define what your function does on empty inputs.

### Examples

Count the negative transactions in a budget, then compare how a product accumulator and a running minimum keep track of their results.

```python
# Example: Common Loop Patterns

# Define count_negative; its body runs when the function is called.
def count_negative(values):
    count = 0
    # Repeat the indented body for the values or condition below.
    for value in values:
        if value < 0:
            count += 1
    return count

def factorial(number):
    product = 1
    while number > 1:
        product *= number
        number -= 1
    return product

print(count_negative([-4, 0, -2, 7]))
print(factorial(5), factorial(0))
```

```text
2
120 1
```

**How it works.** `count` increases only for negative values. In `factorial(5)`, `product` accumulates 5 × 4 × 3 × 2. The loop skips `factorial(0)`, leaving the initial product at 1.

```python
# Example: Common Loop Patterns

# Define smallest; its body runs when the function is called.
def smallest(values):
    if len(values) == 0:
        return None
    best = values[0]
    # Repeat the indented body for the values or condition below.
    for value in values:
        if value < best:
            best = value
    return best

print(smallest([4, 1, 7]))
```

```text
1
```

**How it works.** `best` starts at 4, drops to 1, and stays there when the loop sees 7. An empty input returns `None` before indexing.

## Index-Based and Nested Loops

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Use range(len(values)) when you need positions, such as checking adjacent differences or assigning to individual list items. Assigning to the **loop variable** itself only changes that name. In a **nested loop**, the inner loop starts again for each iteration of the outer loop.

### Examples

Check whether a sequence has equal gaps. Then use the same idea to compare the gaps between train arrivals.

```python
# Example: Index-Based and Nested Loops

# Define is_arithmetic; its body runs when the function is called.
def is_arithmetic(values):
    if len(values) < 3:
        return True
    difference = values[1] - values[0]
    # Repeat the indented body for the values or condition below.
    for index in range(2, len(values)):
        if values[index] - values[index - 1] != difference:
            return False
    return True

print(is_arithmetic([2, 5, 8, 11]))
for row in range(2):
    for column in range(3):
        print(row, column)
```

```text
True
0 0
0 1
0 2
1 0
1 1
1 2
```

**How it works.** The first gap defines the expected difference. Each later pair is checked against it. The nested loops then print 2 × 3 coordinate pairs.

```python
# Example: Index-Based and Nested Loops

arrivals = [8, 18, 29]
# Repeat the indented body for the values or condition below.
for index in range(1, len(arrivals)):
    # Display the result so it can be checked.
    print(arrivals[index] - arrivals[index - 1])
```

```text
10
11
```

**How it works.** Starting at index 1 gives each entry a previous neighbor. The gaps differ, so these arrivals are not equally spaced.

## Two-Dimensional Lists

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A grid can be represented as a **list of rows**. Access a cell with grid[row][column]. When rows can have different lengths, use the current row's length. An increment can **mutate** cells through their indices. Build each row independently to avoid sharing one row object across the grid.

### Example

A small display stores a brightness value at every row and column. Count the lit pixels and brighten each of them by one step.

```python
# Example: Two-Dimensional Lists

pixels = [[0, 2, 0], [3, 0, 5]]
lit_count = 0
# Repeat the indented body for the values or condition below.
for row in pixels:
    # Repeat the indented body for the values or condition below.
    for column in range(len(row)):
        if row[column] > 0:
            lit_count += 1
            row[column] += 1
print(lit_count, pixels)
```

```text
3 [[0, 3, 0], [4, 0, 6]]
```

**How it works.** Each positive cell increments `lit_count`. Assigning to `row[column]` changes the actual cell. The zero cells stay unchanged.

## Sentinel Loops, Break, Continue, and Bubble Sort

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A continuous loop can repeatedly serve requests. Some loops discover whether to stop partway through an iteration, after reading a value. Use break to exit the **nearest loop** on that stop condition. continue skips the rest of the current iteration. A **sentinel** is a designated stop value.

**Bubble sort** makes passes over neighboring pairs and swaps any out-of-order pair. A pass moves the largest remaining item to the end of the unsorted region. Shrink that region after each pass. Exit early if a pass performs no swaps.

### Examples

Watch a loop skip empty words, sort a list of scores, and stop taking café orders when the last customer says “done.”

```python
# Example: Sentinel Loops, Break, Continue, and Bubble Sort

# Define words_before_stop; its body runs when the function is called.
def words_before_stop(tokens):
    result = []
    # Repeat the indented body for the values or condition below.
    for word in tokens:
        if word == "STOP":
            break
        if word == "":
            continue
        result.append(word.upper())
    return result

print(words_before_stop(["hello", "", "uci", "STOP", "later"]))
```

```text
['HELLO', 'UCI']
```

**How it works.** `continue` skips the empty string. `break` stops at `STOP`, so `later` never reaches the result.

```python
# Example: Sentinel Loops, Break, Continue, and Bubble Sort

# Define bubble_sort; its body runs when the function is called.
def bubble_sort(values):
    # Repeat the indented body for the values or condition below.
    for end in range(len(values) - 1, 0, -1):
        swapped = False
        for index in range(end):
            if values[index] > values[index + 1]:
                values[index], values[index + 1] = values[index + 1], values[index]
                swapped = True
        if not swapped:
            break

scores = [7, 2, 7, 1]
bubble_sort(scores)
print(scores)
```

```text
[1, 2, 7, 7]
```

**How it works.** Each pass compares neighbors. If a pair is out of order, it swaps them. A pass with zero swaps tells the function the remaining items are already sorted.

```python
# Example: Sentinel Loops, Break, Continue, and Bubble Sort

orders = iter(["tea", "coffee", "done", "milk"])
# Repeat the indented body for the values or condition below.
while True:
    order = next(orders)
    if order == "done":
        break
    # Display the result so it can be checked.
    print("Make", order)
```

```text
Make tea
Make coffee
```

**How it works.** The loop reads an order before it can check the stop condition. The example guarantees a sentinel. Milk remains unread when the loop exits.

## Quick Review: Common Traps

### Printing and returning

**Use.** Use `print()` to show a message. Use `return` when the caller needs a value for another calculation.

**Difference.** **Printing** writes text to the screen. **Returning** passes a value back. Reaching the end of a function without returning a value produces `None`.

```python
# Example: Printing and returning

# Define show_total; its body runs when the function is called.
def show_total():
    # Display the result so it can be checked.
    print(12)

def get_total():
    return 12

print(show_total())
print(get_total() + 3)
```

```text
12
None
15
```

### Mutation and rebinding in a function

**Use.** Append to a passed-in list when you intend to update it. Return a fresh list when the caller should decide whether to replace it.

**Difference.** **Mutation** edits the shared object. **Rebinding** a parameter points only that local name at another object.

```python
# Example: Mutation and rebinding in a function

# Define edit; its body runs when the function is called.
def edit(items):
    # Mutate the existing list by adding one item.
    items.append("tea")
    items = ["coffee"]
    return items

order = ["water"]
new_order = edit(order)
print(order, new_order)
```

```text
['water', 'tea'] ['coffee']
```

### One-item tuple and parenthesized value

**Use.** Add a comma when an operation expects a tuple and you have just one item.

**Difference.** The **comma** creates the one-item tuple. Parentheses by themselves can group an expression.

```python
# Example: One-item tuple and parenthesized value

# Display the result so it can be checked.
print(type(("tea")).__name__)
# Display the result so it can be checked.
print(type(("tea",)).__name__)
```

```text
str
tuple
```

### Separate if statements and if/elif

**Use.** Use separate `if` statements to attach several labels. Use `if/elif` for one category, with the most specific condition first.

**Difference.** Separate **conditions** are all checked. An **if/elif chain** takes the first matching branch.

```python
# Example: Separate if statements and if/elif

score = 95
if score >= 90:
    # Display the result so it can be checked.
    print("A")
if score >= 60:
    # Display the result so it can be checked.
    print("Pass")

if score >= 90:
    print("A")
elif score >= 60:
    print("Pass")
```

```text
A
Pass
A
```

### Break and continue

**Use.** Use `continue` for a blank entry you want to skip and `break` for a stop signal that ends the loop.

**Difference.** **Continue** skips the rest of the current iteration. **Break** exits the nearest loop.

```python
# Example: Break and continue

# Repeat the indented body for the values or condition below.
for order in ["", "tea", "STOP", "coffee"]:
    if order == "":
        continue
    if order == "STOP":
        break
    # Display the result so it can be checked.
    print(order)
```

```text
tea
```

# Designing, Debugging, and Testing Programs

## When to Use Functions

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Extract a function when a group of steps has a clear purpose, makes a larger function easier to read, or is needed at more than one call site. Name it after what it does. Its **contract** describes the meaning and type of each input, expected constraints, and what it returns or changes. A caller can treat the function as a **black box**. A maintainer can inspect the implementation as a **white box**.

**Type hints** communicate intended types. Python still executes normal calls without enforcing those hints automatically.

### Example

Three friends are splitting a bill. Put the calculation in a function they can reuse for the next meal.

```python
# Example: When to Use Functions

# Define share_cost; its body runs when the function is called.
def share_cost(total: float, people: int) -> float:
    """Return each person's share. Requires people to be positive."""
    return total / people

# Display the result so it can be checked.
print(share_cost(36, 3))
```

```text
12.0
```

**How it works.** The annotation describes the intended types, and the docstring requires a positive head count. With 36 dollars and three people, the function returns 12.

## Debugging

### Learning goals

- Read a traceback from the final line upward.
- Reproduce a failure with the smallest useful input.
- Fix the cause rather than hiding the exception.

### Key ideas

A **traceback** lists the calls active when an exception occurred. Start at the bottom for the exception type and message, then use the lowest relevant file and line to inspect the failing expression. Read earlier frames to learn what input reached it. A **silent bug** finishes execution but produces an incorrect value. Reproduce it using a small input with a known answer.

A debugger pauses a running program so you can inspect the stack and local variables. Put a **breakpoint** before a suspicious line and run to it. **Step Into** opens a called function, **Step Over** runs the call and stays in the current function, and **Step Out** finishes the current function and returns to the caller. IDLE exposes similar controls through its Debugger menu.

### Examples

```python
# Example: Debugging

# Define spread; its body runs when the function is called.
def spread(values):
    top = max(values)
    bottom = min(values)  # Inspect values, top, and bottom here.
    return top - bottom

# Display the result so it can be checked.
print(spread([2, 9, 4]))
# Try spread([]) in a shell and read the traceback.
```

```text
7
```

**How it works.** For `[2, 9, 4]`, inspect `top = 9` and `bottom = 2`, then verify the difference is 7. With an empty list, the traceback points to `max()`, the first operation that fails.

```python
# Example: Debugging

prices = [4, 6]
wrong_total = prices[0] - prices[1]
correct_total = sum(prices)
# Display the result so it can be checked.
print("Observed:", wrong_total)
# Display the result so it can be checked.
print("Expected:", correct_total)
```

```text
Observed: -2
Expected: 10
```

**How it works.** Both expressions run successfully. Subtraction is the silent bug. A cart with prices 4 and 6 should total 10.

## Testing

### Learning goals

- Choose normal, boundary, and invalid test categories.
- Predict an expected result before running the test.
- Keep tests independent and repeatable.

### Key ideas

- **Black-box tests.** Start from the **specification**. Calculate each expected result independently.
- **White-box tests.** Read the implementation and choose inputs that exercise its decisions.
- **Line coverage.** Which lines ran?
- **Branch coverage.** Which outcomes of each decision ran, including an implicit false branch?

Test ordinary inputs, thresholds and their neighbors, empty containers, and invalid inputs when the contract defines an error. Preserve unit tests so you can rerun them after a change and catch regressions. Coverage tells you what ran. **Assertions** tell you whether you got the expected result.

### Example

Suppose 40 hours is the cutoff for a benefit. Check the answer immediately below, at, and above the cutoff.

```python
# Example: Testing

# Define qualifies; its body runs when the function is called.
def qualifies(hours):
    return hours >= 40

assert qualifies(39) is False
assert qualifies(40) is True
assert qualifies(41) is True
```

**Expected result.** No output. The assertions pass.

**How it works.** The three assertions exercise a value below the threshold, exactly at it, and above it. A passing assertion prints nothing. A failed assertion raises `AssertionError`.

## String Methods

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Use quotes and **escapes** to represent text with punctuation, tabs, backslashes, or newlines. Triple quotes allow **multiline literals**. A backslash escape such as \n is represented by one character at runtime. **Slice** a string or list with [start:stop:step]. The stop is excluded, omitted bounds use the ends of the sequence, and a negative step can reverse it.

String methods return new values. find() returns the first matching index or -1. count() counts **nonoverlapping matches**. Use lower(), upper(), and capitalize() for case changes, strip() and split() for parsing, replace() for substitutions, and str.maketrans() with translate() for per-character substitutions.

### Examples

A calendar app needs to split a pasted appointment into date, time, and AM or PM. Then clean up a room label without changing the original.

```python
# Example: String Methods

event = " 09/14 11:15 AM "
date, time, period = event.strip().split()
# Display the result so it can be checked.
print(date[:2], time[-2:], period.lower())
# Display the result so it can be checked.
print(date.find("/"))
print(date.translate(str.maketrans("/", "-")))
```

```text
09 15 am
2
09-14
```

**How it works.** `strip()` trims the pasted entry and `split()` yields three parts. `date[:2]` selects the month. `find()` locates the slash and `translate()` changes it to a hyphen.

```python
# Example: String Methods

entry = "  Room 42  "
clean = entry.strip()
# Display the result so it can be checked.
print(clean.lower())
# Display the result so it can be checked.
print(clean.replace("Room", "Lab"))
print(clean)
```

```text
room 42
Lab 42
Room 42
```

**How it works.** Lowercasing and replacing produce separate strings. `clean` still holds the trimmed original.

## Searching, Filtering, and Accumulating Sequences

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A **search** can stop after it finds the first match. A **filter** examines each item and keeps every match. An **accumulator** can compute a total, a count, or the concatenation of item values. For an average, decide what an empty collection means before dividing. When working with named tuples, read the relevant field in the condition or calculation and keep the original record when filtering.

### Example

A venue pulls the adults from its guest list and works out their average age.

```python
# Example: Searching, Filtering, and Accumulating Sequences

from collections import namedtuple

Person = namedtuple("Person", "name age")
people = [Person("Mina", 19), Person("Sofia", 16), Person("Eli", 21)]
adults = []
total_age = 0
# Repeat the indented body for the values or condition below.
for person in people:
    if person.age >= 18:
        # Mutate the existing list by adding one item.
        adults.append(person)
        total_age += person.age

if adults:
    print([person.name for person in adults])
    print(total_age / len(adults))
```

```text
['Mina', 'Eli']
20.0
```

**How it works.** The loop adds Mina and Eli to `adults` and totals their ages as 40. The `if adults` check prevents dividing by zero when nobody qualifies.

## Organizing a Program

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Break a movie tracker into a **command loop**, parsing, and operations such as add, delete, sort, and report. Use a named tuple for one movie and a list of those records for the collection. Design each function's **interface** before joining the parts. Start with a **stub** that exposes parsed arguments, test each function independently, and then test that commands reach the correct functions.

The first whitespace separates a command from its arguments. In this simple input format, commas separate fields, while spaces inside each field are meaningful. A file format that allows embedded commas needs escaping or a CSV parser.

### Example

A movie tracker turns one typed command into a record. The spaces in the movie title need to survive parsing.

```python
# Example: Organizing a Program

from collections import namedtuple

Movie = namedtuple("Movie", "year title rating director")

# Define parse_add; its body runs when the function is called.
def parse_add(line):
    command, payload = line.strip().split(maxsplit=1)
    if command != "add":
        raise ValueError("expected an add command")
    year, title, rating, director = (part.strip() for part in payload.split(","))
    return Movie(int(year), title, float(rating), director)

movie = parse_add("add 2022, The Quiet Lake, 8.2, Sam Lee")
# Display the result so it can be checked.
print(movie.title)
```

```text
The Quiet Lake
```

**How it works.** `maxsplit=1` keeps the entire argument string together. Splitting that payload on commas preserves the spaces in `The Quiet Lake`. The parser converts the year and rating before building the record.

## Quick Review: Common Traps

### Exceptions and silent bugs

**Use.** Read the traceback for a crash. For a suspicious result, compare it with a known expected answer.

**Difference.** An unhandled **exception** interrupts execution. A **silent bug** allows execution to finish with the wrong result.

```python
# Example: Exceptions and silent bugs

# Display the result so it can be checked.
print("Observed:", 8 - 3, "Expected sum:", 11)
try:
    # Display the result so it can be checked.
    print(int("three"))
except ValueError:
    print("ValueError: the text is not an integer.")
```

```text
Observed: 5 Expected sum: 11
ValueError: the text is not an integer.
```

### Black-box and white-box tests

**Use.** From the specification, test that a discount starts at age 65. From the implementation, choose inputs that execute each branch.

**Difference.** **Black-box tests** come from required behavior. **White-box tests** come from how the code is written. A boundary input can help both.

```python
# Example: Black-box and white-box tests

# Define fare; its body runs when the function is called.
def fare(age):
    if age >= 65:
        return 2
    return 4

# Display the result so it can be checked.
print(fare(64), fare(65), fare(66))
```

```text
4 2 2
```

### Indexing and slicing

**Use.** Use an index to read one character. Use a slice to extract a range, such as a city prefix.

**Difference.** An **index** selects one item and raises `IndexError` when out of range. A **slice** excludes its stop and clips to the available items.

```python
# Example: Indexing and slicing

label = "UCI"
# Display the result so it can be checked.
print(label[1], label[1:9])
try:
    # Display the result so it can be checked.
    print(label[9])
except IndexError:
    print("IndexError")
```

```text
C CI
IndexError
```

### Searching and filtering

**Use.** Search when you only need to know whether a value exists. Filter when you need every matching item.

**Difference.** **Searching** can stop after the first match. **Filtering** checks all items and retains the matches.

```python
# Example: Searching and filtering

orders = ["tea", "coffee", "tea"]
# Display the result so it can be checked.
print("tea" in orders)
# Display the result so it can be checked.
print([order for order in orders if order == "tea"])
```

```text
True
['tea', 'tea']
```

# Files and Dictionaries

## Reading and Writing Text Files

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A file system organizes files in directories. An **absolute path** starts from a file system root. A **relative path** is interpreted from the program's current working directory. open() returns a **file object**. Use a with block to close it even when processing fails. In text mode, specify the **encoding** when you know it.

Mode "r" reads, "w" creates or truncates, and "a" creates or appends. Adding "b" opens a **binary file**. read() reads the remaining text, readline() reads the next line, and readlines() returns a list of remaining lines. Iterating over an open file reads one line at a time. A line may retain its newline. write() accepts a string and writes exactly those characters.

Read the entire file when you need the full text at once. Count words by splitting the text, or count lines or find the longest line with one pass. To copy selected lines, open the source in read mode and a different destination in write mode, then write each line that satisfies the condition.

### Example

Save two lines of study notes and reopen the file to find the longer line.

```python
# Example: Reading and Writing Text Files

from pathlib import Path
from tempfile import TemporaryDirectory

# Enter the context; cleanup is guaranteed when this block ends.
with TemporaryDirectory() as folder:
    path = Path(folder) / "notes.txt"
    # Enter the context; cleanup is guaranteed when this block ends.
    with path.open("w", encoding="utf-8") as output:
        output.write("Tea\nGreen tea\n")

    with path.open("r", encoding="utf-8") as source:
        longest = max((line.rstrip("\n") for line in source), key=len, default="")
    print(longest)
```

```text
Green tea
```

**How it works.** The first `with` block writes two lines and closes the file. The second reads line by line. Stripping each newline lets `max(..., key=len)` choose the longest line by visible text.

## Saving and Loading Python Objects

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

**Serialization** stores the state of an object as data. pickle.dump() writes a Python object to an open **binary stream** and pickle.load() reads it back. Pickled bytes are designed for Python to read. Load pickles only from a trusted source, because loading a pickle can execute code.

For a file on disk, open a destination with "wb" and reopen it with "rb" to load it.

### Example

A study tracker saves its section count so it can restore the same state later.

```python
# Example: Saving and Loading Python Objects

from io import BytesIO
import pickle

stream = BytesIO()
pickle.dump(["ICS 31", {"sections_done": 4}], stream)
stream.seek(0)
record = pickle.load(stream)
# Display the result so it can be checked.
print(record[1]["sections_done"])
```

```text
4
```

**How it works.** `dump()` writes the list and dictionary to the stream. `seek(0)` goes back to the start so `load()` can reconstruct the objects.

## Dictionaries

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A dictionary associates unique, **hashable keys** with values. Strings, numbers, and tuples of hashable elements can be keys. A list cannot be a key. Look up values by key using brackets. Assign to a key to add or replace an entry. Modern Python dictionaries preserve **insertion order**. Membership with in checks keys, len() counts entries, and a missing bracket lookup raises **KeyError**.

keys(), values(), and items() expose the contents. items() yields key/value pairs you can unpack. pop() removes a key and returns its value. update() adds or replaces multiple entries. A dictionary can also represent a table of fixed choices that otherwise requires a chain of comparisons.

### Examples

Look up a room by its campus purpose. Then ask a café menu for a drink it does not list.

```python
# Example: Dictionaries

rooms = {"lab": "ELH 100", "office": "DBH 3011"}
rooms.update({"lab": "ICS 174", "help": "DBH 1412"})
# Display the result so it can be checked.
print(rooms["lab"])
# Display the result so it can be checked.
print("library" in rooms)
for purpose, room in rooms.items():
    print(purpose, room)
```

```text
ICS 174
False
lab ICS 174
office DBH 3011
help DBH 1412
```

**How it works.** `update()` changes the lab’s room and adds a help desk. The membership check looks for a key, so it prints `False` for `"library"`. `items()` gives each purpose and corresponding room.

```python
# Example: Dictionaries

menu = {"tea": 3}
# Display the result so it can be checked.
print(menu.get("coffee", "unavailable"))
# Display the result so it can be checked.
print("coffee" in menu)
```

```text
unavailable
False
```

**How it works.** `get()` supplies the fallback for a missing key. It does not add coffee to the menu.

## Counting, Mapping, and Reducing

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

To count tokens, build a dictionary keyed by token and increment the count each time a token appears. get(key, 0) gives an initial zero for unfamiliar tokens without inserting a key by itself. You can feed the counter by splitting a string or processing text from a file line by line.

map() applies a function to each item and returns an **iterator**. With multiple iterables it pairs corresponding items until the shortest is exhausted. functools.reduce() combines items into a single result, carrying forward the **accumulated value**. An **initializer** provides a result for empty data.

### Example

A café tally counts drink names, then combines the counts into a daily total.

```python
# Example: Counting, Mapping, and Reducing

from functools import reduce

# Define normalize; its body runs when the function is called.
def normalize(word):
    return word.lower().strip(".,!?")

counts = {}
# Repeat the indented body for the values or condition below.
for word in map(normalize, "Tea, coffee, tea!".split()):
    if word:
        counts[word] = counts.get(word, 0) + 1
print(counts)

total = reduce(lambda subtotal, count: subtotal + count, counts.values(), 0)
print(total)
```

```text
{'tea': 2, 'coffee': 1}
3
```

**How it works.** `map()` normalizes each word to lowercase without punctuation. The dictionary counts two teas and one coffee. `reduce()` adds the counts starting from 0.

## Quick Review: Common Traps

### Write mode and append mode

**Use.** Use `"w"` for a fresh report. Use `"a"` when adding a line to an existing log.

**Difference.** **Write mode** truncates an existing file on open. **Append mode** keeps existing content and writes at the end.

```python
# Example: Write mode and append mode

from pathlib import Path
from tempfile import TemporaryDirectory

# Enter the context; cleanup is guaranteed when this block ends.
with TemporaryDirectory() as folder:
    path = Path(folder) / "log.txt"
    path.write_text("Monday\n", encoding="utf-8")  # Write mode.
    # Enter the context; cleanup is guaranteed when this block ends.
    with path.open("a", encoding="utf-8") as log:
        log.write("Tuesday\n")
    print(path.read_text(encoding="utf-8"), end="")
    path.write_text("Wednesday\n", encoding="utf-8")
    print(path.read_text(encoding="utf-8"), end="")
```

```text
Monday
Tuesday
Wednesday
```

Monday and Tuesday are printed before the rewrite. The final file contains only Wednesday.

### Bracket lookup and get

**Use.** Use brackets for a key that must exist. Use `get(key, default)` when a missing key has a meaningful fallback.

**Difference.** A missing **bracket lookup** raises `KeyError`. `get()` returns the default without inserting the key.

```python
# Example: Bracket lookup and get

counts = {"tea": 2}
# Display the result so it can be checked.
print(counts.get("coffee", 0))
# Display the result so it can be checked.
print("coffee" in counts)
try:
    print(counts["coffee"])
except KeyError:
    print("KeyError")
```

```text
0
False
KeyError
```

### Dictionary keys and values

**Use.** Check keys to find out whether a drink is listed. Check values to find out whether any drink costs a dollar.

**Difference.** `in` on a dictionary checks its **keys**. `in` on `menu.values()` checks its **values**.

```python
# Example: Dictionary keys and values

menu = {"tea": 1, "coffee": 3}
# Display the result so it can be checked.
print("tea" in menu)
# Display the result so it can be checked.
print(1 in menu)
print(1 in menu.values())
```

```text
True
False
True
```

### Map and reduce

**Use.** Use `map()` to convert each price to cents. Use `reduce()` to combine values into one result.

**Difference.** **Map** gives an iterator of transformed items. **Reduce** returns one accumulated value.

```python
# Example: Map and reduce

from functools import reduce

prices = [2, 3, 4]
# Display the result so it can be checked.
print(list(map(lambda price: price * 100, prices)))
# Display the result so it can be checked.
print(reduce(lambda total, price: total + price, prices, 0))
```

```text
[200, 300, 400]
9
```

# Namespaces, Classes, and Advanced Topics

## Names and Scope

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A **namespace** associates names with objects. Each function call has its own **local namespace**. Parameters and names assigned in that function are normally local. The module has a **global namespace** that lives beyond a single call. Encapsulation through local variables lets a caller use a function without knowing the names it uses internally.

For a bare name, Python checks local, enclosing function, global, then built-in scope. A local binding can **shadow** a global name. If a name is considered local because it is assigned in the function, reading it before that assignment raises **UnboundLocalError**. A global declaration allows rebinding a module-level name inside a function. Returning a computed value usually makes the dependency clearer.

### Examples

A cashier tries a promotional rate for one quote. Compare it with the default rate that the other calls still use.

```python
# Example: Names and Scope

rate = 3

# Define total; its body runs when the function is called.
def total(units):
    return units * rate

# Define preview; its body runs when the function is called.
def preview(units):
    rate = 7
    return units * rate

print(total(4), preview(4), rate)
```

```text
12 28 3
```

**How it works.** `total()` reads the module’s `rate` of 3. `preview()` reads its own `rate` of 7. The third output confirms the module value is still 3.

```python
# Example: Names and Scope

balance = 20

# Define read_balance; its body runs when the function is called.
def read_balance():
    balance = 5
    return balance

# Display the result so it can be checked.
print(read_balance())
print(balance)
```

```text
5
20
```

**How it works.** The local binding shadows the global binding while the function runs. The module still has a balance of 20.

## Modules and Imports

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A module groups definitions and statements in a Python file. Importing first locates the module, executes its **top-level code** if it is being loaded for the first time, and binds the requested name. The **module object's namespace** holds its attributes. Python checks the directories in sys.path when searching for ordinary module files.

import math binds the module. import math as geometry binds the same module under an alias. from math import sqrt binds a selected attribute directly. A **wildcard import** introduces many names at once and can obscure their origin. A **main guard** can keep a demonstration from running during import.

### Example

Use three import forms to calculate a rectangle’s diagonal and access the same constant through two names.

```python
# Example: Modules and Imports

import math
import math as geometry
from math import sqrt

# Define diagonal; its body runs when the function is called.
def diagonal(width, height):
    return sqrt(width ** 2 + height ** 2)

if __name__ == "__main__":
    # Display the result so it can be checked.
    print(diagonal(3, 4))
    print(math.pi == geometry.pi)
```

```text
5.0
True
```

**How it works.** The first two imports bind the module to different names. The third binds just `sqrt`. The main guard runs the demonstration when you execute this file directly.

## Defining Classes

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A class describes a kind of object and its operations. A call such as Point(2, 3) creates an **instance**. Python calls __init__ to initialize it. Each call to an instance method receives that instance as **self**. An **instance attribute** such as self.x belongs to one object. A **class attribute** is shared through the class unless an instance shadows it.

Put per-object mutable data on the instance. Use **default arguments** when a single initializer should support different numbers of arguments. A class docstring describes the abstraction. Methods such as move() and coordinates() define what callers can do with it.

### Example

A map pin and a delivery van each have coordinates. Move the van and check where the pin is afterward.

```python
# Example: Defining Classes

# Define a new type named Point.
class Point:
    """Represent a point on a two-dimensional plane."""

    dimensions = 2

    # Define __init__; its body runs when the function is called.
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

    def coordinates(self):
        return self.x, self.y

origin = Point()
position = Point(3, 4)
position.move(-1, 2)
print(origin.coordinates(), position.coordinates())
```

```text
(0, 0) (2, 6)
```

**How it works.** `Point()` uses 0 for each default coordinate. `position.move(-1, 2)` changes only that second instance, shifting its coordinates from `(3, 4)` to `(2, 6)`.

## Container Classes

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A container can represent a collection behind an **interface** of its own. A Deck contains Card objects with a rank and suit. Its operations can shuffle cards or deal one card. A queue is **first in, first out**. Enqueue adds at the rear and dequeue takes from the front. Hiding the storage behind those methods lets you change the implementation while keeping callers' code compatible.

### Example

A café makes orders in the order customers placed them. Add two orders and serve the first.

```python
# Example: Container Classes

# Define a new type named Queue.
class Queue:
    # Define __init__; its body runs when the function is called.
    def __init__(self):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        return self._items.pop(0)

    def is_empty(self):
        return len(self._items) == 0

queue = Queue()
queue.enqueue("first")
queue.enqueue("second")
print(queue.dequeue())
```

```text
first
```

**How it works.** `enqueue()` appends each order to the rear. `dequeue()` removes index 0, so the first order leaves even though a second order has already arrived.

On an empty queue, `pop()` raises `IndexError`. Section 6.8 shows how the class can express that failure in its own terms.

## Operator Methods and Object Representations

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Python uses **special methods** to implement operations on classes. Implement __add__ for +, __len__ for len(), and __eq__ for **value-based equality**. A comparison or binary operator can return NotImplemented for an unsupported operand type, letting Python apply its fallback. __repr__ should give a **developer-facing representation**, ideally unambiguous. __str__ supplies readable text for print() and str(). Without __str__, Python can use __repr__ for display.

### Example

Add two market orders by combining matching quantities. Then see how Python displays the resulting pair and compares it with an expected one.

```python
# Example: Operator Methods and Object Representations

# Define a new type named Pair.
class Pair:
    # Define __init__; its body runs when the function is called.
    def __init__(self, first, second):
        self.values = (first, second)

    def __repr__(self):
        first, second = self.values
        return f"Pair({first!r}, {second!r})"

    def __str__(self):
        return f"{self.values[0]} and {self.values[1]}"

    def __len__(self):
        return len(self.values)

    def __add__(self, other):
        if not isinstance(other, Pair):
            return NotImplemented
        return Pair(self.values[0] + other.values[0], self.values[1] + other.values[1])

    def __eq__(self, other):
        if not isinstance(other, Pair):
            return NotImplemented
        return self.values == other.values

combined = Pair(1, 2) + Pair(3, 4)
print(combined, repr(combined), len(combined))
assert combined == Pair(4, 6)
```

```text
4 and 6 Pair(4, 6) 2
```

**How it works.** `__add__` adds corresponding entries. `print()` shows the friendly text from `__str__`, `repr()` shows the reconstructible form, and `__eq__` lets the assertion compare the contents.

## Inheritance, Overriding, and Extending

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A **subclass** inherits methods and attributes from a **base class**. Define a method with the same name to **override** it. Call super() when the new method should build on the inherited behavior. For example, a custom list can reuse list's indexing, length, and construction while changing just one operation. **Composition** is another option when you want to expose only a small subset of a container's operations.

### Example

A sign-up list ignores a duplicate when someone uses its custom `append()` method.

```python
# Example: Inheritance, Overriding, and Extending

# Define a new type named UniqueList.
class UniqueList(list):
    # Define append; its body runs when the function is called.
    def append(self, value):
        if value not in self:
            super().append(value)

numbers = UniqueList([1, 2])
numbers.append(2)
numbers.append(3)
print(numbers, len(numbers))
```

```text
[1, 2, 3] 3
```

**How it works.** The overridden `append()` checks for duplicates. `super().append(value)` calls the normal list operation only for a new value. Appending 2 has no effect and appending 3 succeeds.

This example customizes append() specifically. Other inherited construction and update methods still follow list behavior.

## Exceptions

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

An error can raise an **exception object** and interrupt normal control flow. Python leaves the current block and searches outward through calling functions for a **matching handler**. If nothing catches the exception, the program displays a **traceback**. Common exceptions include ZeroDivisionError, IndexError, KeyError, TypeError, ValueError, and OSError.

Use a small try block around the operation you expect might fail. Use separate except clauses for cases that need different responses. A handler catches the named exception and its subclasses, so put specific handlers before broader ones. else runs when the try suite finishes normally, and **finally** supplies cleanup even when an exception propagates.

### Examples

```python
# Example: Exceptions

# Define display_ratio; its body runs when the function is called.
def display_ratio(text):
    try:
        value = 100 / int(text)
    except ValueError:
        # Display the result so it can be checked.
        print("Enter an integer.")
    except ZeroDivisionError:
        print("Enter a nonzero integer.")
    else:
        print(value)

display_ratio("4")
display_ratio("0")
display_ratio("four")
```

```text
25.0
Enter a nonzero integer.
Enter an integer.
```

**How it works.** `"4"` produces 25.0 and reaches `else`. `"0"` is valid numeric input but triggers the division handler. `"four"` triggers the conversion handler before division starts.

```python
# Example: Exceptions

try:
    seats = int("three")
except ValueError as error:
    # Display the result so it can be checked.
    print(type(error).__name__)
finally:
    # Display the result so it can be checked.
    print("Reservation check finished.")
```

```text
ValueError
Reservation check finished.
```

**How it works.** The conversion raises `ValueError`. The handler reports its type and `finally` prints the closing message.

## Raising and Defining Exceptions

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Use raise when a function cannot fulfill its **contract**. A **domain-specific exception** lets callers handle a failure without depending on an underlying data structure. Define one by subclassing Exception or a more suitable exception type. A **bare raise** inside a handler propagates the original exception.

### Example

A ticket counter needs a clear error when nobody is waiting. Give the queue its own exception type.

```python
# Example: Raising and Defining Exceptions

# Define a new type named EmptyQueueError.
class EmptyQueueError(Exception):
    """An operation requires an item in the queue."""

# Define a new type named Queue.
class Queue:
    def __init__(self):
        self._items = []

    def dequeue(self):
        if not self._items:
            raise EmptyQueueError("the queue has no items")
        return self._items.pop(0)

try:
    Queue().dequeue()
except EmptyQueueError as error:
    print(error)
```

```text
the queue has no items
```

**How it works.** `Queue().dequeue()` encounters the empty list and raises `EmptyQueueError`. The caller handles that specific failure using the class’s public error type.

## Formatted Output and Regular Expressions

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

print() uses sep between arguments and end after the final argument. Both are configurable. str.format() replaces fields inside braces with arguments. Fields can use automatic positions, explicit indices, or names. A **format specification** can set alignment, field width, number type, or decimal precision. A width is a minimum. Use `d` for decimal integers, `b` for binary, `x` for hexadecimal, `f` for fixed-point, `e` for scientific notation, or `%` for percentages. Double braces to print a literal brace in a format string.

A **regular expression** describes text to match. Literal characters match themselves. Use **character classes** such as [A-Z] and \d, . for a wildcard, anchors ^ and $, | for alternatives, parentheses for groups, and ?, *, +, or {n} for repetition. Use raw strings for patterns with backslashes. Escape a special character when you want it literally. Repetition is greedy by default. Append `?` to a **quantifier**, as in `.*?`, to match as little as possible.

re.search() looks throughout the string. re.match() checks the beginning. re.fullmatch() requires the whole string to match. A successful match gives a **Match object** with group(), start(), end(), and span(). Test the result before accessing its groups. findall() collects matches, split() separates on a pattern, sub() replaces matches, and compile() prepares a reusable pattern.

### Examples

Format a course summary into aligned columns, then search a message for course codes.

```python
# Example: Formatted Output and Regular Expressions

# Display the result so it can be checked.
print("Department", "Course", sep=" / ", end="\n\n")
# Display the result so it can be checked.
print("{title:<12} {units:>3d} {done:>7.1%}".format(
    title="ICS 31", units=4, done=0.725
))
print("{1:02d}:{0:02d}".format(5, 9))
```

```text
Department / Course

ICS 31         4   72.5%
09:05
```

**How it works.** The first call controls the separator and trailing line breaks. The named fields pad the title, right-align the units, and display 0.725 as 72.5%. The last call reorders its two inputs before zero-padding them.

```python
# Example: Formatted Output and Regular Expressions

import re

course = re.compile(r"\b([A-Z]{2,4})\s*(\d{2,3})\b")
text = "Try ICS 31 and CSE 90."
match = course.search(text)
if match:
    # Display the result so it can be checked.
    print(match.group(1), match.group(2), match.span())
# Display the result so it can be checked.
print(course.findall(text))
print(re.split(r"[,;]\s*", "A, B; C"))
print(course.sub("[course]", text))
```

```text
ICS 31 (4, 10)
[('ICS', '31'), ('CSE', '90')]
['A', 'B', 'C']
Try [course] and [course].
```

**How it works.** The groups capture the department letters and course number. `search()` finds the first code, `findall()` captures both, and `sub()` replaces each one.

## Recursion

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

A recursive function solves a problem by calling itself on a smaller version of the problem.

- **Base case.** Give the answer directly.
- **Recursive case.** Call the function on a smaller input and use its answer.
- **Trace both directions.** `factorial(3)` calls down to `factorial(0)`. The return values build back up as `1 → 1 → 2 → 6`.

### Examples

Trace a factorial and print digits in reverse. Then count a stack of boxes by removing one box per call.

```python
# Example: Recursion

# Define factorial; its body runs when the function is called.
def factorial(n):
    """Return n factorial for a nonnegative integer."""
    if n < 0:
        raise ValueError("factorial requires n >= 0")
    if n == 0:
        return 1
    return n * factorial(n - 1)

# Define reverse_digits; its body runs when the function is called.
def reverse_digits(n):
    """Print a nonnegative integer's digits from right to left."""
    print(n % 10)
    if n >= 10:
        reverse_digits(n // 10)

print(factorial(3))
reverse_digits(402)
```

```text
6
2
0
4
```

**How it works.** `factorial(3)` multiplies on the return path. `reverse_digits(402)` prints the last digit first and removes it with floor division before calling itself again.

A countdown prints before the recursive call. Printing after the recursive call reverses the order. To print digits from left to right, recurse on n // 10 before printing n % 10.

```python
# Example: Recursion

# Define count_boxes; its body runs when the function is called.
def count_boxes(boxes):
    if not boxes:
        return 0
    return 1 + count_boxes(boxes[1:])

# Display the result so it can be checked.
print(count_boxes(["large", "medium", "small"]))
print(count_boxes([]))
```

```text
3
0
```

**How it works.** Each call removes one box and adds 1 to the returned count. The empty list supplies 0 and stops the recursion.

## Fibonacci, Call Stacks, and Recursion Costs

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

The Fibonacci **recurrence** has two base cases, F(0) = 0 and F(1) = 1. Larger terms sum the two preceding terms. Direct recursion expresses the rule clearly, but calculating F(5) causes F(3) to be calculated more than once. The number of calls grows **exponentially**. An iterative solution carries just the two most recent values and makes a linear number of updates.

Each active call has a **stack frame** holding its parameters, locals, and the point execution returns to. Frames are released as calls return in reverse order. Very deep recursion can raise **RecursionError**. Compare call depth, repeated work, and clarity when choosing between recursion and iteration.

### Example

```python
# Example: Fibonacci, Call Stacks, and Recursion Costs

# Define recursive_fib; its body runs when the function is called.
def recursive_fib(n):
    if n <= 1:
        return n
    return recursive_fib(n - 1) + recursive_fib(n - 2)

# Define iterative_fib; its body runs when the function is called.
def iterative_fib(n):
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous

assert recursive_fib(8) == iterative_fib(8) == 21
```

**Expected result.** No output. The assertions pass.

**How it works.** Both functions compute 21. The recursive version branches into two calls for most inputs. The iterative version updates two variables once per term.

## Quick Review: Common Traps

### Local and global names

**Use.** Keep a temporary quote inside its function. Keep a shared default at module level when several functions need it.

**Difference.** A **local name** belongs to a function call. A **global name** belongs to its module. A local name can shadow a global name.

```python
# Example: Local and global names

rate = 3

# Define quote; its body runs when the function is called.
def quote():
    rate = 5
    return rate

# Display the result so it can be checked.
print(quote(), rate)
```

```text
5 3
```

### Class and instance attributes

**Use.** Put a shared setting on the class. Put each user’s mutable list on that user’s instance in `__init__()`.

**Difference.** A **class attribute** can be read through multiple instances. An **instance attribute** belongs to one object.

```python
# Example: Class and instance attributes

# Define a new type named Cart.
class Cart:
    currency = "USD"

    # Define __init__; its body runs when the function is called.
    def __init__(self):
        self.items = []

first, second = Cart(), Cart()
first.items.append("tea")
print(first.currency, second.currency)
print(first.items, second.items)
```

```text
USD USD
['tea'] []
```

### Raising and catching exceptions

**Use.** Raise an exception where you detect bad data. Catch it where you can explain the problem or recover.

**Difference.** **Raise** interrupts the normal path and sends an exception outward. A matching **except** block handles it.

```python
# Example: Raising and catching exceptions

# Define reserve; its body runs when the function is called.
def reserve(seats):
    if seats <= 0:
        raise ValueError("Choose at least one seat.")
    return seats

try:
    reserve(0)
except ValueError as error:
    # Display the result so it can be checked.
    print(error)
```

```text
Choose at least one seat.
```

### Regex search, match, and full match

**Use.** Use `search()` to find a number anywhere, `match()` to check the start, and `fullmatch()` to validate the whole string.

**Difference.** Each returns a **match object** on success and `None` on failure. The methods differ in where the pattern must match.

```python
# Example: Regex search, match, and full match

import re

# Display the result so it can be checked.
print(bool(re.search(r"\d+", "Room 42")))
# Display the result so it can be checked.
print(bool(re.match(r"\d+", "Room 42")))
print(bool(re.fullmatch(r"\d+", "42A")))
print(bool(re.fullmatch(r"\d+", "42")))
```

```text
True
False
False
True
```

### Base case and recursive case

**Use.** Give an immediate answer for the simplest input. For a larger input, call the same function on a smaller input that moves toward that answer.

**Difference.** The **base case** stops the calls. The **recursive case** uses the smaller answer to build the current one.

```python
# Example: Base case and recursive case

# Define sum_to; its body runs when the function is called.
def sum_to(n):
    if n == 0:
        return 0
    return n + sum_to(n - 1)

# Display the result so it can be checked.
print(sum_to(0), sum_to(3))
```

```text
0 6
```
