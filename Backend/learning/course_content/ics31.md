# Python Fundamentals

## Course Roadmap: Start Here

Start with expressions and basic types, then learn control flow, functions, files, and object-oriented programming.

### Run your first file

Save the following as hello.py, then run python3 hello.py in a terminal in the same directory.

```python
name = "Maya"
print("Hello,", name)                 # Hello, Maya
```

```text
Hello, Maya
```

Interactive mode evaluates one expression at a time. A saved script executes statements in order; only explicitly printed results are displayed. In a shell, >>> is the prompt, not something you type. Indentation is part of the language. Save and rerun the file after edits.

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

### From high-level instructions to a result

```python
b = 4
c = 7
a = b + c                            # read both values, add, bind a
print(a)                             # 11
```

```text
11
```

A CPU performs operations using machine instructions. Assembly uses human-readable instruction mnemonics; a high-level expression hides register and memory-management details. Python implementations may translate source to bytecode before executing it. Syntax describes acceptable program structure; semantics describes what that program means. A syntax mistake is detected before that code runs, whereas an error such as dividing by zero occurs during execution.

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
print(2 + 3 * 4)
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
dumplings = 17
people = 5
print(dumplings // people, "each")
print(dumplings % people, "left over")
```

```text
3 each
2 left over
```

**How it works.** Floor division counts complete portions. The remainder is what is left after those portions are served.

### Translate ordinary arithmetic into expressions

```python
print(25 - 21)                       # age difference: 4
print(round(14.99 + 27.95 + 19.83, 2)) # total: 62.77
print(20 * 15)                       # rectangle area: 300
print(2 ** 10)                       # 1024, not 20
print(min(3, 1, 8, -2, 5, -3, 0))    # -3
print(17 // 5, 17 % 5)               # 3 whole groups, 2 left over
print(-17 // 5, -17 % 5)             # -4 3 (floor, not truncate)
```

```text
4
62.77
300
1024
-3
3 2
-4 3
```

The operators // and % satisfy a = (a // b) * b + a % b for integers and nonzero b. Parentheses explicitly group an expression. For example 2 ** 3 ** 2 is 2 ** (3 ** 2), while (2 ** 3) ** 2 is 64.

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
temperature = 72
is_windy = False
print(65 <= temperature <= 80 and not is_windy)

items = []
print(len(items) > 0 and items[0] == "tea")
```

```text
True
False
```

**How it works.** `72` is inside the range and `not is_windy` is true. For the empty list, the false length check stops `and` before it can read `items[0]`.

Try reversing the two conditions. Reading `items[0]` first raises `IndexError` because the list is empty.

### Compare first, then combine conditions

```python
age = 21
has_id = True
print(age >= 18 and has_id)          # True
print(not (age < 18))                # True
print(3 == 4 - 2)                    # False
print(1 <= age <= 25)                # True; chained comparison

denominator = 0
print(denominator != 0 and 10 / denominator > 2)  # False, no division
```

```text
True
True
False
True
False
```

| a | b | a and b | a or b |
| --- | --- | --- | --- |
| False | False | False | False |
| False | True | False | True |
| True | False | False | True |
| True | True | True | True |

Python's and/or operators actually return selected operands, which may not be Boolean values. Use comparisons or bool() when you need exactly True or False. Comparison operators bind more tightly than not, and, or in that order.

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
ticket_count = 3
ticket_count = ticket_count + 2
ticket_price = 12
print(ticket_count * ticket_price)
```

```text
60
```

**How it works.** The right side reads the old count, adds 2, and stores 5 under the same name. That makes the final calculation `5 * 12`.

```python
balance = 20
original_balance = balance
balance += 5
print(original_balance, balance)
```

```text
20 25
```

**How it works.** Adding 5 rebinds `balance`. The earlier name still refers to the number 20.

### Trace binding versus copying

```python
x = 5
y = x
x = x + 3
print(x, y)                          # 8 5; y was not changed
x, y = y, x                          # evaluate both RHS values before binding
print(x, y)                          # 5 8
```

```text
8 5
5 8
```

Names are case sensitive. A name can begin with a letter or underscore and may contain digits after the first character. Keywords such as if and for cannot be variable names. Avoid hiding built-in names like list and str. Assignment is a statement, not a mathematical equality declaration.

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
label = "Irvine"
print(label[0], label[-1], len(label))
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
gate = "B12"
print(gate[-2:])

try:
    print(gate[3])
except IndexError:
    print("IndexError: index 3 is outside a three-character string.")
```

```text
12
IndexError: index 3 is outside a three-character string.
```

**How it works.** The last two characters are the gate number. The valid nonnegative indices are 0 to 2. The error handler reports the out-of-range index.

### Draw the positions before slicing

```python
word = "Python"
print(word[0], word[-1])             # P n
print(word[1:4])                     # yth
print(word[:3], word[3:])            # Pyt hon
print(word[::2], word[::-1])         # Pto nohtyP
print("th" in word, "TH" in word)    # True False
```

```text
P n
yth
Pyt hon
Pto nohtyP
True False
```

| Character | P | y | t | h | o | n |
| --- | --- | --- | --- | --- | --- | --- |
| Positive index | 0 | 1 | 2 | 3 | 4 | 5 |
| Negative index | -6 | -5 | -4 | -3 | -2 | -1 |

A single out-of-range index raises IndexError. Slices normally clip to the available range. Strings cannot be modified in place: word[0] = "J" is invalid, but word = "J" + word[1:] creates and binds a new string.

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
prices = [12, 8, 12]
prices[0] = 10
# Mutate the existing list by adding one item.
prices.append(9)
prices.remove(12)
prices.sort()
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
waitlist = ["Mina", "Eli", "Ada"]
result = waitlist.sort()
print(waitlist)
print(result)
```

```text
['Ada', 'Eli', 'Mina']
None
```

**How it works.** `sort()` changes the original list and returns `None`. Keep using `waitlist` after sorting.

### Inspect the list after each operation

```python
items = [3, 1, 3]
items.append(7)                      # [3, 1, 3, 7]
items.extend([8, 9])                 # [3, 1, 3, 7, 8, 9]
items.insert(1, 2)                   # [3, 2, 1, 3, 7, 8, 9]
items.remove(3)                      # remove first matching value
last = items.pop()                   # return/remove 9
print(items, last)                   # [2, 1, 3, 7, 8] 9
print(items.count(3), items.index(7)) # 1 3
print(sorted(items))                 # new sorted list
items.reverse()                      # mutate existing list
print(items)                         # [8, 7, 3, 1, 2]
```

```text
[2, 1, 3, 7, 8] 9
1 3
[1, 2, 3, 7, 8]
[8, 7, 3, 1, 2]
```

Append adds one object, even if it is itself a list. Extend inserts each element from an iterable. Remove searches by value; pop removes by index and returns the removed object. Most mutating list methods return None, so do not assign items = items.sort().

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
import math

entry = "  Irvine, UCI, ICS 31 "
print(entry.strip().split(", "))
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

### Separate input from parsing

```python
line = "  Mia, 95, ICS31 "
tokens = line.strip().split(",")
name = tokens[0].strip()
score = int(tokens[1])               # int handles surrounding whitespace
course = tokens[2].strip()
print(name, score, course)           # Mia 95 ICS31
print("a,,b".split(","))              # ['a', '', 'b']
print(" a   b ".split())              # ['a', 'b']
```

```text
Mia 95 ICS31
['a', '', 'b']
['a', 'b']
```

Input pauses execution until the user enters a line; the returned value is always text. Parsing separates that text into meaningful fields. Do not use eval to convert ordinary user input.

```python
import math
from math import pi

radius = 10
print(math.sqrt(3**2 + 4**2))         # 5.0
print(round(pi * radius**2, 2))      # 314.16
print(math.hypot(5, 5) <= radius)    # True, inside disk centered at origin
```

```text
5.0
314.16
True
```

## Quick Review: Common Traps

### Mutable and immutable

**Use.** Pick a list for a grocery list you’ll edit. Pick a string for one piece of text, such as an item name.

**Difference.** A **mutable** object can change in place. An **immutable** object keeps its value. A string method returns a new string you can save.

```python
items = ["tea"]
# Mutate the existing list by adding one item.
items.append("milk")
name = "tea"
upper_name = name.upper()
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
print(17 / 5, 17 // 5, 17 % 5)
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
seats = 4
print(seats == 5)
seats = 5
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
prices = [8, 3, 5]
print(sorted(prices), prices)
result = prices.sort()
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
for letter in "UCI":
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

### Trace range and the loop variable

```python
for index in range(2, 8, 2):
    print(index)                     # 2, 4, 6 on separate lines

for character in "Apple":
    print(character)                 # one character per iteration

print(list(range(5, 0, -2)))         # [5, 3, 1]
print(list(range(3, 3)))             # []
```

```text
2
4
6
A
p
p
l
e
[5, 3, 1]
[]
```

range contains integers at the specified step up to but excluding stop. A negative step counts downward. A zero step raises ValueError. Use a for loop when you can describe what values to visit; no manual increment is necessary.

## Numbers and Booleans

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Key ideas

Every Python value is an object with a **type**. int represents **whole numbers**, float approximates real numbers, and bool represents True and False. Complex numbers use j for the imaginary part. Many operators work across numeric types. True division produces a float for real integer inputs. **Floating-point values** can round, so exact equality can surprise you.

### Example

```python
print(type(3), type(3.0), type(True))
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

### Types determine which operations work

```python
print(type(10).__name__)             # int
print(type(10.0).__name__)           # float
print(type(2 + 3j).__name__)         # complex
print(type(True).__name__)           # bool
print(3 + 0.5)                       # 3.5
print(4 / 2, 4 // 2)                # 2.0 2
print(0.1 + 0.2 == 0.3)             # False: binary floating-point approximation
```

```text
int
float
complex
bool
3.5
2.0 2
False
```

Python integers grow as needed, constrained by memory; floats have finite precision. Complex numbers support arithmetic but not ordering comparisons such as <. The bool type is a subclass of int, so True + True evaluates to 2, although Boolean arithmetic is rarely the clearest way to write a condition.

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
raw_hours = " 8 "
hours = int(raw_hours)
print(hours + 1)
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
text = "2.5"

try:
    print(int(text))
except ValueError:
    print("Read a decimal with float():", float(text))
```

```text
Read a decimal with float(): 2.5
```

**How it works.** `int()` expects an integer string. `float()` can read a string with a decimal point.

### Choose the constructor that matches the desired result

```python
print(int(" 42 "))                  # 42
print(int(-3.9))                    # -3: truncates toward zero
print(float("3.9"))                 # 3.9
print(str(25) + " credits")          # 25 credits
print(bool("False"), bool(""))      # True False
print(list("abc"))                   # ['a', 'b', 'c']
```

```text
42
-3
3.9
25 credits
True False
['a', 'b', 'c']
```

Nonempty text is truthy regardless of its spelling. Converting "3.9" directly to int fails; use float first only if discarding its decimal portion is intentional. Constructors don't change the original variable unless the result is assigned back.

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
import math

course_code = "ICS 31"
print(type(course_code) is str)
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

### Methods and functions have different call syntax

```python
text = "Irvine"
print(text.upper())                 # IRVINE
print(text.count("i"))              # 1, lowercase only
print(len(text))                    # 6; built-in function accepts text
print(isinstance(text, str))        # True
print(type(text) is str)            # True

copy = text.lower()
print(text, copy)                    # Irvine irvine
```

```text
IRVINE
1
6
True
True
Irvine irvine
```

A function receives objects as arguments. A method is accessed through an object or class, and its behavior can depend on that object. Calling a nonexistent method raises AttributeError. Prefer isinstance when values of related subclasses are acceptable.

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
response = "12"  # To prompt instead, use input("How many seats? ").
seats = int(response)
print("Requested seats:", seats)

if seats > 10:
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
temperature = 68
if temperature < 60:
    print("Bring a jacket.")
print("Ready to leave.")
```

```text
Ready to leave.
```

**How it works.** The one-way condition is false, so Python skips the indented line and still prints the dedented line.

### Interactive input, output, and independent ifs

```python
# Run interactively; input waits for the user.
name = input("Enter your name: ")
age = int(input("Enter your age: "))
print(f"{name}, next year you will be {age + 1}!")

if age >= 18:
    print("Adult")
else:
    print("Minor")
print("Finished")                    # outside the conditional; always runs
```

For name Marie and age 17, the message reports 18 next year, then Minor and Finished. An if suite begins after the colon and is indented. Mixing incorrect indentation can cause IndentationError. Use and to require both conditions, such as hits > 10 and shield == 0.

## Quick Review: Common Traps

### Looping over values and indices

**Use.** Loop over values to read them. Loop over indices when you need to replace particular list entries.

**Difference.** Reassigning a **loop variable** changes its binding. Assigning to `prices[index]` replaces an item in the original list.

```python
prices = [4, 7]
for price in prices:
    price += 1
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
print(list(range(1, 4)))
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
reply = "007"  # Simulates what input() reads.
print(reply + "1")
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
if 2 > 3:
    print("Large table needed.")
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
def total_price(price, quantity=1, tax_rate=0.08):
    """Return the price of quantity items including sales tax."""
    subtotal = price * quantity
    return subtotal * (1 + tax_rate)

amount = total_price(10, quantity=2)
print(round(amount, 2))
print(total_price(10))
```

```text
21.6
10.8
```

**How it works.** `price` gets 10 by position. The first call overrides `quantity` with 2 and uses the default tax rate, giving 21.60. The second call uses the defaults for both quantity and tax.

```python
def trays_needed(cookies):
    return (cookies + 11) // 12

trays = trays_needed(25)
print(trays, "trays")
```

```text
3 trays
```

**How it works.** After adding 11, floor division rounds the number of trays up. The function returns 3 and the caller decides how to display it.

### Parameters, defaults, docstrings and repeated calls

```python
def welcome(name, greeting="Hello"):
    """Build a greeting without printing it."""
    return f"{greeting}, {name}!"

message = welcome("Julie")           # uses the default greeting
print(message)                       # Hello, Julie!
print(welcome(greeting="Hi", name="Leo"))  # Hi, Leo!
```

```text
Hello, Julie!
Hi, Leo!
```

Required arguments must be supplied. Optional parameters provide default values. Positional arguments bind by order and keyword arguments by name. A docstring is the first string in a function body; help can retrieve it.

```python
def show_welcome(name):
    print("Welcome,", name)

result = show_welcome("Julie")       # prints immediately
print(result)                        # None: no explicit return
```

```text
Welcome, Julie
None
```

Returning a value lets another function use it. Printing shows it to the user. Code after an unconditional return in that path will not run.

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
from collections import namedtuple

Book = namedtuple("Book", ["title", "year"])
books = [Book("River", 2024), Book("Forest", 2020)]
books.sort(key=lambda book: book.year)
title, year = books[0]
print(title, year)
print(books[0].title)
```

```text
Forest 2020
Forest
```

**How it works.** The sort key reads the year from each record. `Forest` comes first because 2020 is earlier than 2024. You can unpack both fields or read just `.title`.

### Represent records rather than unrelated variables

```python
from collections import namedtuple

Movie = namedtuple("Movie", "title year rating director")
movies = [
    Movie("Orbit", 2022, 7.5, "Chen"),
    Movie("River", 2020, 8.1, "Lee"),
]
title, year, rating, director = movies[0]
assert title == movies[0].title
assert sorted(movies, key=lambda movie: movie.year)[0].title == "River"
updated = movies[0]._replace(rating=8.0)
assert movies[0].rating == 7.5
assert updated.rating == 8.0
```

A namedtuple is a tuple with named fields and supports unpacking and indexing. It is immutable; _replace returns a new record. A one-element tuple needs a comma: (3,) not (3). Sorting ordinary tuples compares their items from left to right, so choose the key that represents the intended ordering.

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
def swap_ends(values):
    if len(values) >= 2:
        values[0], values[-1] = values[-1], values[0]

original = [10, 20, 30]
alias = original
swap_ends(alias)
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
def put_on_sale(price):
    price = price - 5
    return price

original_price = 30
print(put_on_sale(original_price))
print(original_price)
```

```text
25
30
```

**How it works.** The local parameter is rebound to 25. The caller’s name remains bound to 30.

### Swapping the first two items in place

```python
def swap_first_two(values):
    if len(values) >= 2:
        values[0], values[1] = values[1], values[0]

words = ["one", "two", "three"]
swap_first_two(words)
assert words == ["two", "one", "three"]
singleton = ["one"]
swap_first_two(singleton)
assert singleton == ["one"]
```

The caller and parameter refer to the same list. Swapping its elements changes the object the caller can see. If the function instead did values = values[::-1], that would only rebind its local parameter to a new list.

```python
a = [1, 2]
b = a
c = a.copy()
b.append(3)
assert a == [1, 2, 3]
assert c == [1, 2]
```

Copy is shallow: nested mutable objects remain shared unless copied separately.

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
def water_temperature(temp):
    if temp >= 90:
        return "hot"
    elif temp >= 60:
        return "warm"
    else:
        return "cool"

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

### Put the narrow or higher threshold first

```python
def grade(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    else:
        return "Below C"

assert grade(95) == "A"
assert grade(80) == "B"
assert grade(79) == "C"
```

If the score >= 70 condition were first, 95 would return C. Independent if statements are useful when several actions can all apply, while elif picks only the first matching condition. Test exact boundaries, just below them and just above.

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
def count_negative(values):
    count = 0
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
def smallest(values):
    if len(values) == 0:
        return None
    best = values[0]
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

### Find an index, count matches and accumulate results

```python
def first_negative(values):
    index = 0
    while index < len(values):
        if values[index] < 0:
            return index
        index += 1                   # make progress toward the end
    return -1                        # examined every item without a match

assert first_negative([3, 1, -7, -4, 9]) == 2
assert first_negative([1, 2, 3]) == -1
assert first_negative([]) == -1
```

| Iteration | index | value | result |
| --- | --- | --- | --- |
| 1 | 0 | 3 | advance |
| 2 | 1 | 1 | advance |
| 3 | 2 | -7 | return 2 |

A search can stop early; a count checks every item. A sum begins at zero, a product at one, and a maximum should begin with an existing item or an explicit empty-input policy rather than zero.

```python
values = [4, -3, 6, -1]
count = 0
total = 0
for value in values:
    if value < 0:
        count += 1
    total += value
assert count == 2 and total == 6
```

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
def is_arithmetic(values):
    if len(values) < 3:
        return True
    difference = values[1] - values[0]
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
arrivals = [8, 18, 29]
for index in range(1, len(arrivals)):
    print(arrivals[index] - arrivals[index - 1])
```

```text
10
11
```

**How it works.** Starting at index 1 gives each entry a previous neighbor. The gaps differ, so these arrivals are not equally spaced.

### Change list elements versus just the loop variable

```python
values = [2, 4, 6]
for value in values:
    value *= 2                       # rebinds value, not list elements
assert values == [2, 4, 6]

for i in range(len(values)):
    values[i] *= 2                   # assigns to the list at index i
assert values == [4, 8, 12]

for row in range(2):
    for column in range(3):
        print(row, column)
```

```text
0 0
0 1
0 2
1 0
1 1
1 2
```

The nested loop prints six pairs, row 0 columns 0–2 followed by row 1 columns 0–2. The inner loop restarts for each outer iteration. Avoid removing items from a list while traversing it unless you carefully manage positions; building a filtered list is often simpler.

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
pixels = [[0, 2, 0], [3, 0, 5]]
lit_count = 0
for row in pixels:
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

### Create independent rows and traverse them

```python
grid = [[0 for column in range(3)] for row in range(2)]
for row in range(len(grid)):
    for column in range(len(grid[row])):
        grid[row][column] = row + column
assert grid == [[0, 1, 2], [1, 2, 3]]

bad = [[0] * 3] * 2
bad[0][1] = 9
assert bad == [[0, 9, 0], [0, 9, 0]]  # same row referenced twice
```

For a ragged grid, each row may have a different number of columns. The inner loop must use len(grid[row]). Traversing every element visits sum(len(row) for row in grid) cells.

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
def words_before_stop(tokens):
    result = []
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
def bubble_sort(values):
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
orders = iter(["tea", "coffee", "done", "milk"])
while True:
    order = next(orders)
    if order == "done":
        break
    print("Make", order)
```

```text
Make tea
Make coffee
```

**How it works.** The loop reads an order before it can check the stop condition. The example guarantees a sentinel. Milk remains unread when the loop exits.

### Loop-and-a-half pattern

```python
def collect_numbers(entries):
    total = 0
    for entry in entries:
        if entry == "done":          # sentinel is not data
            break
        if not entry.strip():
            continue                 # skip blank entry only
        total += int(entry)
    return total

assert collect_numbers(["2", "", "3", "done", "99"]) == 5
```

In an interactive version, use while True, read input, test the sentinel, then process the value. Break leaves the nearest enclosing loop; continue jumps to that loop's next iteration. The sentinel is inspected before conversion, so "done" cannot accidentally be sent to int().

### Bubble sort trace

Starting with [4, 1, 3], compare neighboring pairs: swap 4 and 1 to make [1, 4, 3], then swap 4 and 3 to make [1, 3, 4]. One pass moves the largest item to its final position. The next pass need not include that final item.

```python
def bubble_sort(values):
    for end in range(len(values) - 1, 0, -1):
        changed = False
        for i in range(end):
            if values[i] > values[i + 1]:
                values[i], values[i + 1] = values[i + 1], values[i]
                changed = True
        if not changed:
            break

a = [4, 1, 3]
bubble_sort(a)
assert a == [1, 3, 4]
```

## Quick Review: Common Traps

### Printing and returning

**Use.** Use `print()` to show a message. Use `return` when the caller needs a value for another calculation.

**Difference.** **Printing** writes text to the screen. **Returning** passes a value back. Reaching the end of a function without returning a value produces `None`.

```python
def show_total():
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
print(type(("tea")).__name__)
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
score = 95
if score >= 90:
    print("A")
if score >= 60:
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
for order in ["", "tea", "STOP", "coffee"]:
    if order == "":
        continue
    if order == "STOP":
        break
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
def share_cost(total: float, people: int) -> float:
    """Return each person's share. Requires people to be positive."""
    return total / people

print(share_cost(36, 3))
```

```text
12.0
```

**How it works.** The annotation describes the intended types, and the docstring requires a positive head count. With 36 dollars and three people, the function returns 12.

### Document the contract

```python
def average(values):
    """Return arithmetic mean of a nonempty sequence of numbers."""
    if not values:
        raise ValueError("average needs at least one value")
    return sum(values) / len(values)

assert average([2, 6]) == 4
```

A function's interface specifies inputs, constraints, return value and observable effects. Its implementation is the particular algorithm inside. A caller should not need implementation details. Use helper functions to isolate a testable responsibility rather than merely to reduce line count.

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
def spread(values):
    top = max(values)
    bottom = min(values)  # Inspect values, top, and bottom here.
    return top - bottom

print(spread([2, 9, 4]))
# Try spread([]) in a shell and read the traceback.
```

```text
7
```

**How it works.** For `[2, 9, 4]`, inspect `top = 9` and `bottom = 2`, then verify the difference is 7. With an empty list, the traceback points to `max()`, the first operation that fails.

```python
prices = [4, 6]
wrong_total = prices[0] - prices[1]
correct_total = sum(prices)
print("Observed:", wrong_total)
print("Expected:", correct_total)
```

```text
Observed: -2
Expected: 10
```

**How it works.** Both expressions run successfully. Subtraction is the silent bug. A cart with prices 4 and 6 should total 10.

### Follow the call stack and inspect changing variables

```python
def calculate(x):
    doubled = x * 2
    return doubled + 1

def total(x):
    base = 1
    result = calculate(x + 1)
    return base + result

print(total(3))                      # 10
```

```text
10
```

Trace: total receives 3; base becomes 1; calculate receives 4; doubled becomes 8; calculate returns 9; total returns 10. If calculate mistakenly subtracts 1, the script still finishes but reports 8. This is a logic bug, not a runtime exception.

A debugger can pause at a breakpoint. In IDLE's debugger or an editor, step into to follow a function call, step over to execute the call without entering it, step out to finish the current frame, and continue to run until the next breakpoint. Inspect current locals and the call stack. Choose the first point at which an expected variable value differs from the actual one.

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
def qualifies(hours):
    return hours >= 40

assert qualifies(39) is False
assert qualifies(40) is True
assert qualifies(41) is True
```

**Expected result.** No output. The assertions pass.

**How it works.** The three assertions exercise a value below the threshold, exactly at it, and above it. A passing assertion prints nothing. A failed assertion raises `AssertionError`.

### Boundary tests and branch coverage

```python
from collections import namedtuple

Person = namedtuple("Person", "name age category")
def qualifying_names(people):
    result = []
    for person in people:
        if person.category == "staff":
            if person.age >= 40:
                result.append(person.name)
    return result

assert qualifying_names([]) == []
assert qualifying_names([Person("A", 39, "staff")]) == []
assert qualifying_names([Person("B", 40, "staff")]) == ["B"]
assert qualifying_names([Person("C", 41, "guest")]) == []
assert qualifying_names([Person("D", 41, "staff")]) == ["D"]
```

Use specifications for black-box expected answers. White-box tests exercise both true and false outcomes of each if, and cases where a loop runs zero, one, or many times. Line coverage alone cannot prove every branch was checked. Even full branch coverage does not prove correctness for every input. Choose empty/small inputs, duplicated records, boundary values, and invalid input when the contract defines its behavior.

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
event = " 09/14 11:15 AM "
date, time, period = event.strip().split()
print(date[:2], time[-2:], period.lower())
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
entry = "  Room 42  "
clean = entry.strip()
print(clean.lower())
print(clean.replace("Room", "Lab"))
print(clean)
```

```text
room 42
Lab 42
Room 42
```

**How it works.** Lowercasing and replacing produce separate strings. `clean` still holds the trimmed original.

### Slicing, replacing and examining text

```python
letters = list("abcdefgh")
assert letters[:4] == ["a", "b", "c", "d"]
assert letters[3:6] == ["d", "e", "f"]
assert letters[3:4] == ["d"]         # slice still returns a list
assert letters[5:7] == ["f", "g"]
assert letters[3:] == ["d", "e", "f", "g", "h"]

text = "  Hello, World! "
assert text.strip().lower() == "hello, world!"
assert text.find("World") == 9
assert text.replace("World", "Python") == "  Hello, Python! "
assert "-".join(["a", "b", "c"]) == "a-b-c"
assert "Room 21".translate(str.maketrans("", "", "0123456789")) == "Room "
```

find returns -1 when no match exists; index raises ValueError. Strip removes characters at the edges, not every occurrence inside the string. Join combines strings using its receiving separator. Translate maps or deletes individual characters using a translation table; replace substitutes substrings.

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
from collections import namedtuple

Person = namedtuple("Person", "name age")
people = [Person("Mina", 19), Person("Sofia", 16), Person("Eli", 21)]
adults = []
total_age = 0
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

### Filter complete namedtuple records

```python
from collections import namedtuple

Movie = namedtuple("Movie", "title year rating")
movies = [Movie("A", 2022, 8), Movie("B", 2020, 5), Movie("C", 2026, 9)]
def highly_rated(movies, minimum):
    selected = []
    for movie in movies:
        if movie.rating >= minimum:
            selected.append(movie)    # keep the entire record
    return selected

assert highly_rated(movies, 8) == [movies[0], movies[2]]
assert sum(movie.rating for movie in movies) == 22
```

Filtering creates a subset of items; mapping transforms each item; reduction accumulates a single value. Searching may return the first item or position instead. An empty filter returns an empty list; an empty average requires an explicit policy.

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
from collections import namedtuple

Movie = namedtuple("Movie", "year title rating director")

def parse_add(line):
    command, payload = line.strip().split(maxsplit=1)
    if command != "add":
        raise ValueError("expected an add command")
    year, title, rating, director = (part.strip() for part in payload.split(","))
    return Movie(int(year), title, float(rating), director)

movie = parse_add("add 2022, The Quiet Lake, 8.2, Sam Lee")
print(movie.title)
```

```text
The Quiet Lake
```

**How it works.** `maxsplit=1` keeps the entire argument string together. Splitting that payload on commas preserves the spaces in `The Quiet Lake`. The parser converts the year and rating before building the record.

### Parse a movie-management command without losing spaces in titles

```python
from collections import namedtuple
Movie = namedtuple("Movie", "title year rating director")

def parse_add(line):
    command, separator, arguments = line.partition(" ")
    if command != "addmovie" or not separator:
        raise ValueError("expected addmovie")
    title, year, rating, director = [part.strip() for part in arguments.split(",")]
    return Movie(title, int(year), float(rating), director)

def add_movie(database, line):
    database.append(parse_add(line))

database = []
add_movie(database, "addmovie Avengers Infinity War, 2018, 8.8, Anthony Russo")
assert database[0].title == "Avengers Infinity War"
```

Splitting on every space would separate the words of the title. Partition once at the boundary between the command and payload, then parse fields. For quoted fields containing commas use csv.reader instead. Develop a command shell with stubs before implementing all operations; test parsing, storage and display separately. A stub can simply report the arguments it was called with.

## Quick Review: Common Traps

### Exceptions and silent bugs

**Use.** Read the traceback for a crash. For a suspicious result, compare it with a known expected answer.

**Difference.** An unhandled **exception** interrupts execution. A **silent bug** allows execution to finish with the wrong result.

```python
print("Observed:", 8 - 3, "Expected sum:", 11)
try:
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
def fare(age):
    if age >= 65:
        return 2
    return 4

print(fare(64), fare(65), fare(66))
```

```text
4 2 2
```

### Indexing and slicing

**Use.** Use an index to read one character. Use a slice to extract a range, such as a city prefix.

**Difference.** An **index** selects one item and raises `IndexError` when out of range. A **slice** excludes its stop and clips to the available items.

```python
label = "UCI"
print(label[1], label[1:9])
try:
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
orders = ["tea", "coffee", "tea"]
print("tea" in orders)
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

### File modes and a longest-line exercise

```python
from pathlib import Path
from tempfile import TemporaryDirectory

def longest_line(path):
    longest = ""
    with open(path, encoding="utf-8") as file:
        for raw in file:
            line = raw.rstrip("\r\n") # ignore line ending in character count
            if len(line) > len(longest):
                longest = line
    return longest

with TemporaryDirectory() as folder:
    path = Path(folder) / "sample.txt"
    with open(path, "w", encoding="utf-8") as file:
        file.write("rain\nsunshine\ncloud\n")
    assert longest_line(path) == "sunshine"
    with open(path, "a", encoding="utf-8") as file:
        file.write("thunderstorm\n")
    assert longest_line(path) == "thunderstorm"
```

| Mode | Meaning |
| --- | --- |
| r | Read existing file |
| w | Write, truncating an existing file |
| a | Append at end, creating file if absent |
| x | Create new file, fail if it exists |
| rb / wb | Read/write bytes |

read reads the remaining content; readline reads one line; readlines builds a list of lines. Iterating directly processes one line at a time. A file has a current position, so successive reads consume data. Use a with statement for automatic closure.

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
from io import BytesIO
import pickle

stream = BytesIO()
pickle.dump(["ICS 31", {"sections_done": 4}], stream)
stream.seek(0)
record = pickle.load(stream)
print(record[1]["sections_done"])
```

```text
4
```

**How it works.** `dump()` writes the list and dictionary to the stream. `seek(0)` goes back to the start so `load()` can reconstruct the objects.

### Save a data structure and recreate it

```python
import pickle
from io import BytesIO

records = {"Maya": [90, 95], "Leo": [82]}
buffer = BytesIO()
pickle.dump(records, buffer)          # serialize to a binary stream
buffer.seek(0)                       # rewind to the beginning before reading
restored = pickle.load(buffer)
assert restored == records
assert restored is not records       # separate dictionary object
```

Pickle retains many Python-specific data structures but is not safe for untrusted input. JSON is interoperable and convenient for ordinary numbers, strings, arrays and mappings; it does not preserve all Python types (tuples become lists).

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
rooms = {"lab": "ELH 100", "office": "DBH 3011"}
rooms.update({"lab": "ICS 174", "help": "DBH 1412"})
print(rooms["lab"])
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
menu = {"tea": 3}
print(menu.get("coffee", "unavailable"))
print("coffee" in menu)
```

```text
unavailable
False
```

**How it works.** `get()` supplies the fallback for a missing key. It does not add coffee to the menu.

### Employee lookup, counting, and sets

```python
employees = {1001: ["Mia", "Chen"], 1002: ["Leo", "Kim"]}
assert employees[1001] == ["Mia", "Chen"]
employees[1003] = ["Ana", "Patel"]
assert employees.get(9999) is None
for employee_id, name in employees.items():
    print(employee_id, name)
removed = employees.pop(1002)
assert removed == ["Leo", "Kim"]
```

```text
1001 ['Mia', 'Chen']
1002 ['Leo', 'Kim']
1003 ['Ana', 'Patel']
```

A list index is positional; a dictionary key is user-defined and must be hashable. Bracket lookup of a missing key raises KeyError; get returns the specified default without inserting it. Iterate keys with for key in dict, values with values(), and pairs with items(). A dictionary can replace a long equality-based if chain when a key maps directly to a result.

```python
seen = set()
for word in ["red", "blue", "red"]:
    seen.add(word)
assert seen == {"red", "blue"}
assert {"red", "green"} & seen == {"red"}
```

Sets store unique hashable elements. Use set() for an empty set; {} creates an empty dictionary.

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
from functools import reduce

def normalize(word):
    return word.lower().strip(".,!?")

counts = {}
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

### Frequency table and transformations

```python
def word_count(text):
    counts = {}
    for word in text.split():
        counts[word] = counts.get(word, 0) + 1
    return counts

assert word_count("red blue red green") == {"red": 2, "blue": 1, "green": 1}

def mod_five(value):
    return value % 5

assert list(map(mod_five, [0, 4, 7, 2, 9])) == [0, 4, 2, 2, 4]

from functools import reduce
def combine(a, b):
    return a + b

assert reduce(combine, [9, 2, -4, 7], 0) == 14
assert reduce(combine, ["a", "b", "c"], "") == "abc"
```

For each word, get(word, 0) reads zero on its first encounter; subsequent encounters read its existing count. The assignment updates the dictionary. map applies one function per item and returns an iterator. reduce calls its two-argument function with the accumulated value and next input; an initial value makes the empty case well-defined.

## Quick Review: Common Traps

### Write mode and append mode

**Use.** Use `"w"` for a fresh report. Use `"a"` when adding a line to an existing log.

**Difference.** **Write mode** truncates an existing file on open. **Append mode** keeps existing content and writes at the end.

```python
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
counts = {"tea": 2}
print(counts.get("coffee", 0))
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
menu = {"tea": 1, "coffee": 3}
print("tea" in menu)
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
from functools import reduce

prices = [2, 3, 4]
print(list(map(lambda price: price * 100, prices)))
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
rate = 3

def total(units):
    return units * rate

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
balance = 20

def read_balance():
    balance = 5
    return balance

print(read_balance())
print(balance)
```

```text
5
20
```

**How it works.** The local binding shadows the global binding while the function runs. The module still has a balance of 20.

### Local namespaces hide implementation details

```python
rate = 4
def local_rate(amount):
    rate = 6
    return rate * amount

def global_rate(amount):
    return rate * amount

assert local_rate(3) == 18
assert global_rate(3) == 12
assert rate == 4

def change_rate():
    global rate
    rate = 10

change_rate()
assert rate == 10
```

A function call creates its own local bindings for arguments and assignments. A read searches the relevant scopes; assignment normally binds locally. Prefer passing data and returning results instead of changing global state. Calls to a recursive function also have separate local namespaces.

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
import math
import math as geometry
from math import sqrt

def diagonal(width, height):
    return sqrt(width ** 2 + height ** 2)

if __name__ == "__main__":
    print(diagonal(3, 4))
    print(math.pi == geometry.pi)
```

```text
5.0
True
```

**How it works.** The first two imports bind the module to different names. The third binds just `sqrt`. The main guard runs the demonstration when you execute this file directly.

### Three ways to access exported names

```python
import math                            # module namespace
from math import sqrt                  # one imported binding
from math import pi as circle_constant # selected name with alias
assert math.sqrt(16) == sqrt(16) == 4
assert math.pi == circle_constant
```

A module typically comes from a file; importing runs top-level definitions and binds names. The search path includes directories where Python can look for compatible modules. Avoid wildcard import because it can overwrite bindings and obscure where functions were defined. Use a main guard if a reusable module also contains a demonstration.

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
# Define a new type named Point.
class Point:
    """Represent a point on a two-dimensional plane."""

    dimensions = 2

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

### Create, initialize, and query a point

```python
class Point:
    """A position in the plane."""

    def __init__(self, x=0, y=0):
        self.x = x                    # instance attribute
        self.y = y

    def setx(self, x):
        self.x = x

    def getx(self):
        return self.x

    def coordinates(self):
        return self.x, self.y

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

p = Point()
q = Point(3, 4)
p.setx(2)
q.move(1, -2)
assert p.getx() == 2
assert q.coordinates() == (4, 2)
```

The class stores shared definitions; each instance has its own x and y. self identifies the instance on which the method was called. Python supports optional initializer arguments rather than C++-style overloaded definitions with multiple signatures. Defining another __init__ in the same class replaces the previous one.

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
# Define a new type named Queue.
class Queue:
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

### Cards, decks, and queues

```python
class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

class Deck:
    def __init__(self):
        self._cards = [Card(rank, suit)
                       for suit in ("hearts", "spades", "clubs", "diamonds")
                       for rank in range(1, 14)]

    def deal(self):
        return self._cards.pop()

deck = Deck()
card = deck.deal()
assert (card.rank, card.suit) == (13, "diamonds")

class Queue:
    def __init__(self):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        return self._items.pop(0)

q = Queue()
q.enqueue("first")
q.enqueue("second")
assert q.dequeue() == "first"
```

A container controls access to its underlying data through an interface. A queue uses first-in, first-out behavior. A deck contains card objects and deals one at a time. A list-backed front removal moves remaining items; collections.deque is more efficient for a real growing queue. Study the simple representation first.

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
# Define a new type named Pair.
class Pair:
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

### Make custom objects work with Python operators

```python
class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __repr__(self):
        return f"Point({self.x!r}, {self.y!r})"

    def __str__(self):
        return f"({self.x}, {self.y})"

    def __add__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return Point(self.x + other.x, self.y + other.y)

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

p = Point(1, 2)
assert p + Point(3, 4) == Point(4, 6)
assert repr(p) == "Point(1, 2)"
assert str(p) == "(1, 2)"
```

Python routes + through __add__, == through __eq__, len(obj) through __len__, and print(obj) usually through __str__. A representation is especially useful when inspecting a list of objects. A canonical representation resembles an expression that would recreate the value when practical, but never evaluate untrusted text to recreate objects.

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
# Define a new type named UniqueList.
class UniqueList(list):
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

### Reuse list functionality and extend selected behavior

```python
class MyList(list):
    def append(self, item):
        print("Adding:", item)
        super().append(item)         # keep inherited appending behavior

    def first(self):
        return self[0]

values = MyList([1, 2])
values.append(3)
assert values.first() == 1
assert len(values) == 3
assert isinstance(values, list)
```

```text
Adding: 3
```

Inheritance makes the subclass reuse superclass behavior. Overriding supplies an alternative method with the same name. Extending adds new work before or after delegating using super. A child can add entirely new methods as well. Do not modify built-in classes when a small independent wrapper is sufficient.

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
def display_ratio(text):
    try:
        value = 100 / int(text)
    except ValueError:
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
try:
    seats = int("three")
except ValueError as error:
    print(type(error).__name__)
finally:
    print("Reservation check finished.")
```

```text
ValueError
Reservation check finished.
```

**How it works.** The conversion raises `ValueError`. The handler reports its type and `finally` prints the closing message.

### Follow exceptional control flow

```python
def read_score(raw):
    try:
        score = int(raw)
    except ValueError:
        return None
    else:
        return score                  # runs only if try succeeded
    finally:
        print("finished conversion")  # runs on both return paths

assert read_score("90") == 90
assert read_score("abc") is None
```

```text
finished conversion
finished conversion
```

Once a statement raises, Python skips the remaining statements in that try suite and searches for a matching handler. Multiple except clauses distinguish error types; order specific subclasses before broad parent classes. Else runs only on normal try completion. Finally runs during exit even when the try returns or raises.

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

### Hide the container implementation behind a meaningful error

```python
class EmptyQueueError(Exception):
    pass

class Queue:
    def __init__(self):
        self._items = []

    def enqueue(self, value):
        self._items.append(value)

    def dequeue(self):
        if not self._items:
            raise EmptyQueueError("cannot dequeue from an empty queue")
        return self._items.pop(0)

q = Queue()
try:
    q.dequeue()
except EmptyQueueError as error:
    print(error)
```

```text
cannot dequeue from an empty queue
```

Clients should not need to know that queue removal uses a list or relies internally on IndexError. A domain-specific exception expresses what the operation means. Raise errors at the point a contract cannot be satisfied. Catch only those errors the caller can handle; avoid silently swallowing unrelated exceptions.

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
print("Department", "Course", sep=" / ", end="\n\n")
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
import re

course = re.compile(r"\b([A-Z]{2,4})\s*(\d{2,3})\b")
text = "Try ICS 31 and CSE 90."
match = course.search(text)
if match:
    print(match.group(1), match.group(2), match.span())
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

### Field width and numeric formatting

```python
product = "morels"
cost = 139
weight = 0.5
print("{:<10} {:>7.2f}".format(product, cost * weight))
# morels       69.50
print(f"{weight:.1%}")                 # 50.0%
print("a", "b", sep="|", end="!\n")    # a|b!
```

```text
morels       69.50
50.0%
a|b!
```

Field width is a minimum, not a maximum. < left-aligns, > right-aligns, ^ centers and .2f displays two fractional digits.

### Pattern syntax and match objects

```python
import re
text = "Room A12, Room B04"
pattern = re.compile(r"Room ([A-Z])(\d{2})")
match = pattern.search(text)
assert match.group(0) == "Room A12"
assert match.group(1) == "A"
assert match.group(2) == "12"
assert pattern.findall(text) == [("A", "12"), ("B", "04")]
assert re.sub(r"\d", "#", text) == "Room A##, Room B##"
assert re.fullmatch(r"[A-Z]\d{2}", "A12") is not None
```

| Syntax | Meaning |
| --- | --- |
| . | any character except newline by default |
| * | zero or more repetitions |
| + | one or more repetitions |
| ? | zero or one repetition |
| {2} | exactly two repetitions |
| [A-Z] | a character in this range |
| \d | digit |
| ^ / $ | beginning / end anchors |
| (pattern) | capture a group |
| a\|b | alternative |

Search finds a match anywhere, match starts at the beginning, and fullmatch requires the complete string. On failure these return None. Match objects expose group, start, end, and span. findall collects matches; finditer provides match objects one at a time. A compiled regex can be reused. Use raw strings for patterns so Python string escapes do not alter regex backslashes.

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
def factorial(n):
    """Return n factorial for a nonnegative integer."""
    if n < 0:
        raise ValueError("factorial requires n >= 0")
    if n == 0:
        return 1
    return n * factorial(n - 1)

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
def count_boxes(boxes):
    if not boxes:
        return 0
    return 1 + count_boxes(boxes[1:])

print(count_boxes(["large", "medium", "small"]))
print(count_boxes([]))
```

```text
3
0
```

**How it works.** Each call removes one box and adds 1 to the returned count. The empty list supplies 0 and stops the recursion.

### Print digits from lowest to highest place

```python
def vertical(number):
    print(number % 10)                # final decimal digit
    if number >= 10:
        vertical(number // 10)        # remove the final digit

vertical(3124)
```

```text
4
2
1
3
```

Each call receives a smaller nonnegative integer; the one-digit case prints once and makes no further call. If we remove the condition, recursion never reaches a stopping point. A separate case can reject negative numbers. For functions that return results, compute small answers and combine them on the way back up the call stack.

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
def recursive_fib(n):
    if n <= 1:
        return n
    return recursive_fib(n - 1) + recursive_fib(n - 2)

def iterative_fib(n):
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous

assert recursive_fib(8) == iterative_fib(8) == 21
```

**Expected result.** No output. The assertions pass.

**How it works.** Both functions compute 21. The recursive version branches into two calls for most inputs. The iterative version updates two variables once per term.

### Compare the call tree with an iterative solution

```python
def fib_recursive(n):
    if n <= 1:                        # n assumed nonnegative
        return n
    return fib_recursive(n - 1) + fib_recursive(n - 2)

def fib_iterative(n):
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous

assert [fib_iterative(n) for n in range(7)] == [0, 1, 1, 2, 3, 5, 8]
assert fib_recursive(6) == fib_iterative(6)
```

For fib_recursive(4), one branch computes fib(3) and the other fib(2); computing fib(3) already computes fib(2), so work is repeated. Runtime grows exponentially in the naive recursive version, but simultaneous stack depth is linear. The iterative version uses a linear number of additions and a constant number of integer variables. A recursive function is a useful fit for nested subproblems, not automatically the fastest technique.

## Quick Review: Common Traps

### Local and global names

**Use.** Keep a temporary quote inside its function. Keep a shared default at module level when several functions need it.

**Difference.** A **local name** belongs to a function call. A **global name** belongs to its module. A local name can shadow a global name.

```python
rate = 3

def quote():
    rate = 5
    return rate

print(quote(), rate)
```

```text
5 3
```

### Class and instance attributes

**Use.** Put a shared setting on the class. Put each user’s mutable list on that user’s instance in `__init__()`.

**Difference.** A **class attribute** can be read through multiple instances. An **instance attribute** belongs to one object.

```python
# Define a new type named Cart.
class Cart:
    currency = "USD"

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
def reserve(seats):
    if seats <= 0:
        raise ValueError("Choose at least one seat.")
    return seats

try:
    reserve(0)
except ValueError as error:
    print(error)
```

```text
Choose at least one seat.
```

### Regex search, match, and full match

**Use.** Use `search()` to find a number anywhere, `match()` to check the start, and `fullmatch()` to validate the whole string.

**Difference.** Each returns a **match object** on success and `None` on failure. The methods differ in where the pattern must match.

```python
import re

print(bool(re.search(r"\d+", "Room 42")))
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
def sum_to(n):
    if n == 0:
        return 0
    return n + sum_to(n - 1)

print(sum_to(0), sum_to(3))
```

```text
0 6
```
