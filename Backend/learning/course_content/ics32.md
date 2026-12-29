# Files, Paths, and Exceptions

## Course Roadmap and Python Review

### What ICS 32 adds

ICS 32 moves beyond small single-file programs. You will organize larger programs, use software libraries, read and write external data, communicate over networks, build graphical programs, and test designs systematically.

### Skills to review first

Before the library-focused topics, make sure you can explain these ideas:

- A value has a type; a variable is a name referring to a value.
- Assignment rebinds a name, while mutation changes an existing object.
- `if` chooses a path, `for` iterates, and `while` repeats while a condition remains true.
- A function receives arguments through parameters and sends a result back with `return`.
- Lists are mutable; strings and tuples are immutable.
- Exceptions report that an operation could not finish normally.

### A reliable learning process

1. Identify the problem the library is supposed to solve.
2. Learn the small number of core objects and operations.
3. Test unfamiliar behavior in a short experiment.
4. Separate external details from the program's core rules.
5. Handle failures at the boundary where they can occur.

### Reading code in this course

For every example, identify the inputs, the objects created, the operation being called, the returned value, and the possible exception. This makes an unfamiliar library call much less mysterious.
## Python Values, Control Flow, and Functions

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Values and variables

- Every value has a type that determines the operations it supports.
- A variable is a name that refers to a value; the name itself has no permanent type.
- Assignment evaluates the right side first and then binds the name on the left.
- Two names can refer to the same mutable object.

```python
# Example: Values and variables

items = ["file", "socket"]
alias = items
# Mutate the existing list by adding one item.
alias.append("window")
# Display the result so it can be checked.
print(items)
```

```text
['file', 'socket', 'window']
```

### Conditions and loops

- `if` selects code based on truth testing.
- `for` visits values from an iterable.
- `while` repeats while its condition remains true.
- Empty collections, numeric zero, `None`, and `False` are false in a Boolean context.
- A loop should make progress toward ending unless it is intentionally an event loop.

### Functions

- Parameters appear in a definition; arguments appear in a call.
- `return` sends a result to the caller and ends the current call.
- `print` displays text but does not substitute for a returned result.
- Local variables exist inside a function call.
- Give each function one clear responsibility and a descriptive name.

```python
# Example: Functions

# Define percentage; its body runs when the function is called.
def percentage(earned: int, possible: int) -> float:
    return earned / possible * 100

result = percentage(18, 20)
# Display the result so it can be checked.
print(f"{result:.1f}%")
```

```text
90.0%
```

## Tuples, Lists, and Type Annotations

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Tuple and list

- A tuple is an ordered immutable sequence.
- A list is an ordered mutable sequence.
- Both support indexing, slicing, iteration, membership tests, and `len()`.
- Use a tuple for a fixed group of values and a list when the collection will change.

### Mutation and copying

- Reassignment changes one name's binding.
- Mutation changes an existing object through every alias.
- `values.copy()` creates a new outer list.
- A shallow copy still shares mutable objects nested inside it.

```python
# Example: Mutation and copying

original = [10, 20]
alias = original
copied = original.copy()

# Mutate the existing list by adding one item.
alias.append(30)
# Display the result so it can be checked.
print(original)
print(copied)
```

```text
[10, 20, 30]
[10, 20]
```

### Type annotations

Annotations document intended types and help static tools, but Python does not normally enforce them at runtime.

- `list[str]` means a list intended to contain strings.
- `tuple[int, int]` describes a two-integer tuple.
- `str | None` means either a string or `None`.
- An annotation does not convert a value.

```python
# Example: Type annotations

# Define first_long_word; its body runs when the function is called.
def first_long_word(words: list[str], minimum: int) -> str | None:
    # Repeat the indented body for the values or condition below.
    for word in words:
        if len(word) >= minimum:
            return word
    return None
```

## File Systems and Paths

### Learning goals

- Distinguish a path from an open file.
- Compare absolute and relative paths.
- Traverse a directory without assuming the working directory.

### Key ideas

An ICS32 program is expected to work with the outside world, so filenames should not be treated as arbitrary strings. A **file system** is a hierarchy: directories contain files and other directories, and every item is reached by following a path through that hierarchy. A path can be **absolute**, beginning from a file-system root, or **relative**, beginning from the program's current working directory.

Effective library use means discovering behavior instead of memorizing a list of functions. Start from the job the program must do, find the relevant standard-library abstraction, read its documentation, and test a small example. For modern Python, `pathlib.Path` represents a path as an object and provides operations whose names describe the intent: joining components with `/`, checking `exists()`, asking `is_file()` or `is_dir()`, and iterating through a directory.

The current working directory is not necessarily the directory containing the script. A relative path such as `data/scores.txt` is interpreted from wherever the process was launched. If a program must locate a resource shipped beside its module, construct the location from `Path(__file__).resolve().parent` rather than assuming the working directory.

Directory trees are naturally **recursive data structures**. A directory can contain smaller directory trees, so walking the entire structure means performing the same operation at each directory and continuing into each child directory. `Path.iterdir()` performs one level of traversal; `Path.rglob()` provides a higher-level recursive search when its behavior matches the problem.

### Examples

```python
# Example: File Systems and Paths

from pathlib import Path

root = Path("course_data")
report = root / "week2" / "scores.txt"

# Display the result so it can be checked.
print(report.name)
# Display the result so it can be checked.
print(report.suffix)
print(report.parent)
```

```text
scores.txt
.txt
course_data/week2
```

**How it works.** The `/` operator creates new `Path` objects; it does not open anything. The same source code lets `pathlib` use the correct path conventions for the operating system.

```python
# Example: File Systems and Paths

from pathlib import Path

# Define python_files; its body runs when the function is called.
def python_files(directory: Path) -> list[Path]:
    found = []
    # Repeat the indented body for the values or condition below.
    for child in directory.iterdir():
        if child.is_dir():
            found.extend(python_files(child))
        elif child.suffix == ".py":
            found.append(child)
    return found
```

**How it works.** Each recursive call solves the same problem for one smaller directory. The base case is implicit: a directory with no children causes the loop to end and returns an empty list.

## File I/O and Error Handling

### Learning goals

- Open text files with the intended mode and encoding.
- Guarantee cleanup with `with`.
- Handle only failures the current layer understands.

### Key ideas

Opening a file acquires an operating-system resource. Reading and writing are only part of the job; the program must also release that resource even when an operation fails. A `with` statement expresses this lifecycle directly. The file is open inside the block and is closed when control leaves it, whether normally, by `return`, or because of an exception.

Choose the file mode deliberately. Mode `"r"` reads text, `"w"` replaces existing text, and `"a"` adds to the end. Text mode performs encoding and newline conversion. When the exact bytes matter, use a binary mode such as `"rb"`. For text that will be shared, specifying `encoding="utf-8"` makes the representation explicit.

An **exception** separates normal results from failures that interrupt normal control flow. A `try` statement can have four roles:

- `try` contains the operation that may fail.
- `except` handles a failure it genuinely knows how to recover from.
- `else` runs only if the `try` suite completed without an exception.
- `finally` runs regardless of how the `try` suite ended and is used for unconditional cleanup.

Catch specific exception types. `except Exception:` often hides programming defects along with expected environmental failures. It is also important not to place unrelated operations inside one enormous `try`; otherwise, the handler cannot tell which operation failed. When a function cannot complete its promised job, allowing the exception to propagate is often more honest than returning a made-up value.

### Examples

```python
# Example: File I/O and Error Handling

from pathlib import Path

# Define read_nonempty_lines; its body runs when the function is called.
def read_nonempty_lines(path: Path) -> list[str]:
    # Enter the context; cleanup is guaranteed when this block ends.
    with path.open("r", encoding="utf-8") as source:
        return [line.strip() for line in source if line.strip()]
```

**How it works.** Iterating over the file reads one line at a time. Leaving the `with` block closes the file before the list is returned.

```python
# Example: File I/O and Error Handling

from pathlib import Path

# Define load_count; its body runs when the function is called.
def load_count(path: Path) -> int:
    try:
        text = path.read_text(encoding="utf-8")
        count = int(text.strip())
    except FileNotFoundError:
        return 0
    except ValueError as error:
        raise ValueError(f"Invalid count in {path}") from error
    else:
        return count

# Display the result so it can be checked.
print(load_count(Path("missing.txt")))
```

```text
0
```

**How it works.** A missing file has an intentional fallback. Invalid contents are a different problem, so the function raises a more informative exception while preserving the original cause.

## Quick Review: Common Traps

### A path and an open file

**Use.** Use `Path` to describe a location and `open()` or `Path.open()` when the program is ready to communicate with that location.

**Difference.** Constructing a path performs no file I/O. A file object owns an external resource and must be closed.

```python
# Example: A path and an open file

from pathlib import Path

path = Path("notes.txt")
# Display the result so it can be checked.
print(path.name)
```

```text
notes.txt
```

### `except` and `finally`

**Use.** Use `except` to recover from a specific failure and `finally` for work that must happen either way.

**Difference.** An `except` suite runs only for a matching exception. A `finally` suite always runs.

# Modules, Testing, and Recursion

## Modules and Libraries

### Learning goals

- Split a program by responsibility.
- Explain import-time execution and caching.
- Keep application startup behind a main guard.

### Key ideas

As programs grow, one file becomes difficult to understand and difficult for multiple people to change safely. A **module** is a Python file with its own global namespace. Splitting a program into modules lets each file own one coherent responsibility and gives other code a smaller public interface to depend on.

`import prices` binds the module object to the name `prices`; `prices.total()` then makes the origin of `total` visible. `from prices import total` binds the function directly. Qualified names often improve clarity because the reader can see which module supplies an operation and different modules can safely use the same attribute name.

The first ordinary import creates a module object and executes the module's top-level statements. Python caches that object in `sys.modules`, so later imports normally reuse it. Top-level code should therefore define constants, functions, and classes rather than ask for input, open windows, or perform a demonstration.

The expression `__name__ == "__main__"` is true only when that file is the program's entry point. A **main guard** allows one module to be both importable and executable. Put the program-driving code in a `main()` function, then call it under the guard.

Names beginning with one underscore communicate that they are non-public implementation details. Python does not enforce this privacy, but cooperating modules should depend only on the public interface. That freedom lets the implementation change without forcing every caller to change.

### Example

```python
# Example: Modules and Libraries

# temperature.py
# Define celsius_to_fahrenheit; its body runs when the function is called.
def celsius_to_fahrenheit(value: float) -> float:
    return value * 9 / 5 + 32

# Define main; its body runs when the function is called.
def main() -> None:
    print(celsius_to_fahrenheit(20))

if __name__ == "__main__":
    main()
```

```text
68.0
```

**How it works.** Running `temperature.py` calls `main()`. Importing it makes the conversion function available without printing anything.

## Testing and Recursive Functions

### Learning goals

- Choose test categories before implementation details.
- Identify a recursive base case and measurable progress.
- Prefer a loop when the data is flat.

### Key ideas

Testing is not the act of trying one convenient example and seeing it work. A test suite chooses cases from meaningful **categories**: typical inputs, boundary values, empty structures, malformed data, and combinations that exercise different branches. When the set of possibilities is infinite, categories let a finite collection of tests provide useful evidence.

An `assert` statement is a compact way to state an expectation while experimenting, but `unittest` provides repeatable test discovery, isolated test methods, richer comparisons, and useful failure reports. A good unit test controls its inputs and checks one behavior. Tests should not depend unnecessarily on the current time, the real network, or files left behind by another test.

Recursion solves a problem by reducing it to smaller instances of the same problem. Every recursive design needs at least one **base case** that returns without another recursive call and a **recursive case** that makes measurable progress toward it. The call stack remembers the unfinished work for each call.

Recursion is appropriate when the data is recursive—directory trees and nested lists are natural examples. A loop is usually clearer for a flat sequence. Python also has a recursion limit, so recursion is not a substitute for every loop.

Trace a recursive function by writing what one call promises, not by imagining all calls simultaneously. If `total_nested(value)` promises the sum inside `value`, then the recursive case can trust the same promise for each nested list.

### Examples

```python
# Example: Testing and Recursive Functions

# Define total_nested; its body runs when the function is called.
def total_nested(value):
    if isinstance(value, int):
        return value

    total = 0
    # Repeat the indented body for the values or condition below.
    for item in value:
        total += total_nested(item)
    return total

print(total_nested([1, [2, 3], [], [4, [5]]]))
```

```text
15
```

**How it works.** An integer is the base case. A list delegates each element to the same function, so nesting depth does not need to be known in advance.

```python
# Example: Testing and Recursive Functions

import unittest

# Define a new type named TotalNestedTests.
class TotalNestedTests(unittest.TestCase):
    # Define test_single_number; its body runs when the function is called.
    def test_single_number(self):
        self.assertEqual(7, total_nested(7))

    def test_empty_list(self):
        self.assertEqual(0, total_nested([]))

    def test_multiple_depths(self):
        self.assertEqual(10, total_nested([1, [2, [3]], 4]))
```

**How it works.** The tests cover both base cases and a recursive case. Each method documents a separate category of behavior.

## Quick Review: Common Traps

### Importing and running

**Use.** Import a module to reuse its definitions; run it as the entry point to start its application behavior.

**Difference.** Imported top-level code still executes. The main guard prevents only the guarded code from running during import.

### Base case and empty input

**Use.** Decide what the smallest valid input means before writing the recursive case.

**Difference.** An empty collection is often a valid base case, not automatically an error.

# Networks and Protocols

## TCP Sockets

### Learning goals

- Identify client, server, address, and port roles.
- Distinguish text from bytes.
- Explain why TCP does not preserve application-message boundaries.

### Key ideas

A network allows programs on different machines—or different processes on one machine—to exchange data. An IP address identifies a network interface, while a **port** identifies a particular service on that machine. The pair tells a client where to connect.

A TCP socket provides a reliable ordered stream of bytes between two endpoints. The client creates a socket and connects to a server address. The server binds to a local address, listens, and accepts incoming connections. TCP preserves byte order, but it does not preserve application-level messages. One `sendall()` call is not guaranteed to correspond to one `recv()` call.

That stream behavior is why a protocol needs framing: newline-terminated messages, a fixed size, or a length prefix. For text protocols, `socket.makefile()` can wrap the socket in a file-like object, allowing line-by-line input and output. The wrapper still communicates across the network, so it must be flushed when output should be sent immediately.

Network data is bytes. Text is an interpretation of bytes using an encoding such as UTF-8. Encode before sending and decode after receiving, or use a text-mode `makefile()` wrapper that performs those conversions consistently.

Networks fail in ordinary ways: hosts are unavailable, connections time out, and peers close early. A client should set appropriate timeouts, close its resources, and report failures at the boundary of the system rather than scattering recovery logic throughout its core model.

### Example

```python
# Example: TCP Sockets

import socket

# Define receive_one_line; its body runs when the function is called.
def receive_one_line(host: str, port: int) -> str:
    # Enter the context; cleanup is guaranteed when this block ends.
    with socket.create_connection((host, port), timeout=5) as connection:
        with connection.makefile("r", encoding="utf-8", newline="\n") as input_stream:
            line = input_stream.readline()
            if line == "":
                raise ConnectionError("Server closed before sending a line")
            return line.rstrip("\n")
```

### Try both ends of a TCP connection locally

The example above is a client function that requires a server. This standalone demonstration uses only your own computer. The operating system chooses an unused port, so no external server is required.

```python
import socket

with socket.socket() as listener:
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    host, port = listener.getsockname()

    with socket.create_connection((host, port), timeout=2) as client:
        peer, _ = listener.accept()
        with peer:
            client.sendall(b"hello\n")
            with peer.makefile("r", encoding="utf-8") as incoming:
                message = incoming.readline().rstrip("\n")
                print(message)
```

```text
hello
```

The listener accepts a local client. The client sends bytes with a newline; the receiving stream collects a complete line and decodes UTF-8. The with blocks close the sockets after the demonstration.

**How it works.** `create_connection()` establishes a TCP connection. `readline()` waits for the protocol's newline delimiter, while the nested `with` statements close both wrappers.

## Named Tuples, Sets, and Dictionaries

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Named tuples

A named tuple is an immutable record whose fields have names. It is clearer than remembering that index `0` means a name and index `1` means a score.

```python
# Example: Named tuples

from typing import NamedTuple

# Define a new type named Student.
class Student(NamedTuple):
    ucinetid: str
    score: int

student = Student("panteater", 92)
# Display the result so it can be checked.
print(student.ucinetid, student.score)
```

```text
panteater 92
```

### Sets

- A set stores unique hashable values.
- Membership testing is its central operation.
- Sets are unordered, so do not rely on display or iteration order.
- `|`, `&`, and `-` compute union, intersection, and difference.

### Dictionaries

- A dictionary maps unique hashable keys to values.
- `mapping[key]` raises `KeyError` when the key is absent.
- `mapping.get(key, default)` provides a fallback.
- `key in mapping` checks keys.
- `items()` iterates over key-value pairs.

```python
# Example: Dictionaries

counts: dict[str, int] = {}
# Repeat the indented body for the values or condition below.
for word in "to be or not to be".split():
    counts[word] = counts.get(word, 0) + 1

# Display the result so it can be checked.
print(counts["to"], counts["be"])
```

```text
2 2
```

## Messages and Protocols

### Learning goals

- Define valid messages and conversation order.
- Separate protocol parsing from the user interface.
- Validate all data received from a peer.

### Key ideas

A **protocol** is the agreement that makes exchanged data meaningful. It specifies valid messages, their order, their delimiters, and what each side must do after receiving one. A socket gives programs a channel; the protocol gives the conversation a grammar.

A network protocol can be compared with a file format. In both cases, producers and consumers need a precise shared representation. A useful protocol description should answer questions that code alone might hide: Who speaks first? Which fields may contain spaces? How are errors reported? How does the receiver know a response has ended?

Keep protocol handling separate from application decisions. One module should encode commands and parse responses; another should implement the game, poll, or other model. This makes the parser testable using strings without requiring a live server and prevents networking details from spreading across the program.

Never trust input merely because it arrived from a server. Validate the command name, number of fields, numeric conversions, and allowed ranges. Raise a protocol-specific exception when the peer violates the agreement. Catching that exception at the user-interface boundary allows the program to explain the failure without continuing with corrupt state.

Collections support protocol clients in different ways. A `namedtuple` gives fixed-position data readable field names. A `set` supports fast membership tests and uniqueness. A `dict` associates keys with values and is often the natural representation for decoded records.

### Example

```python
# Example: Messages and Protocols

# Define a new type named ProtocolError.
class ProtocolError(Exception):
    pass

# Define parse_score; its body runs when the function is called.
def parse_score(line: str) -> tuple[str, int]:
    parts = line.rstrip("\n").split(" ")
    if len(parts) != 3 or parts[0] != "SCORE":
        raise ProtocolError(f"Invalid score response: {line!r}")

    try:
        score = int(parts[2])
    except ValueError as error:
        raise ProtocolError("Score must be an integer") from error

    return parts[1], score

print(parse_score("SCORE mina 42\n"))
```

```text
('mina', 42)
```

**How it works.** The parser verifies structure before converting the score. Callers receive useful Python data or one protocol-specific failure.

## Quick Review: Common Traps

### TCP stream and protocol message

**Use.** Use TCP for reliable ordered bytes and a protocol delimiter to identify complete messages.

**Difference.** TCP does not know where one application message ends and the next begins.

### Text and bytes

**Use.** Encode text before sending bytes and decode received bytes using the agreed encoding.

**Difference.** `"hello"` is text; `b"hello"` is a byte sequence. They are not interchangeable.

# Classes and Interfaces

## Objects and Methods

### Learning goals

- Explain what state belongs in an instance.
- Trace `self` in a method call.
- Protect invariants through a small public interface.

### Key ideas

A class defines a new kind of object by combining state with operations that preserve the meaning of that state. `__init__` initializes each new instance; it does not create the object and it does not return the new instance. Instance methods are functions stored on the class. Calling `counter.increment()` creates a bound method that supplies `counter` as the `self` argument.

Good object design begins with responsibilities, not with converting every dictionary into a class. Ask what state must remain consistent and which operations belong with it. Put per-instance mutable values on `self` inside `__init__`; a mutable class attribute would be shared by every instance.

An object's public interface is the small set of attributes callers are expected to use. A name beginning with `_` communicates that it is a protected implementation detail. Python permits access, but callers that reach inside become coupled to details that may change. Methods can validate updates and maintain invariants that unrestricted attribute mutation would break.

Special methods such as `__repr__`, `__eq__`, and `__len__` let a class participate in Python's existing syntax and built-in operations. Implement them when the operation has a clear meaning for the abstraction, not merely because the method exists.

### Example

```python
# Example: Objects and Methods

# Define a new type named Counter.
class Counter:
    # Define __init__; its body runs when the function is called.
    def __init__(self, start: int = 0):
        self._value = start

    def increment(self, amount: int = 1) -> None:
        if amount < 0:
            raise ValueError("amount must not be negative")
        self._value += amount

    def value(self) -> int:
        return self._value

first = Counter()
second = Counter(10)
first.increment(3)
print(first.value(), second.value())
```

```text
3 10
```

**How it works.** Each instance owns a separate `_value`. The method protects the class invariant by rejecting negative increments.

## Duck Typing

### Learning goals

- Describe the exact behavior a caller requires.
- Use compatible objects without type-switching chains.
- Treat return meanings and exceptions as part of an interface.

### Key ideas

An **interface** is the set of operations a caller expects an object to support. Python often uses **duck typing**: code asks what an object can do rather than requiring it to have one particular declared type. If two unrelated classes implement the needed methods with compatible meanings, the same function can use either one.

This flexibility is valuable only when the classes obey the same behavioral agreement. Merely sharing a method name is not enough. If one `calculate()` method returns a number and another erases a file, their signatures look similar but they do not form a useful interface.

Design the caller around the smallest interface it needs. A function that needs only `area()` should not inspect concrete class names or unrelated attributes. Avoid chains of `isinstance()` checks when polymorphism can put the varying behavior into the objects themselves.

Exceptions are part of an interface. Callers need to know which failures an operation may report. Tests for each implementation can run the same set of behavioral examples, making the informal interface visible and checking that new implementations remain compatible.

### Example

```python
# Example: Duck Typing

# Define a new type named FixedDiscount.
class FixedDiscount:
    # Define __init__; its body runs when the function is called.
    def __init__(self, amount):
        self._amount = amount

    def apply(self, price):
        return max(0, price - self._amount)

class PercentDiscount:
    def __init__(self, percent):
        self._percent = percent

    def apply(self, price):
        return price * (1 - self._percent)

def final_prices(prices, discount):
    return [round(discount.apply(price), 2) for price in prices]

print(final_prices([20, 50], FixedDiscount(5)))
print(final_prices([20, 50], PercentDiscount(0.10)))
```

```text
[15, 45]
[18.0, 45.0]
```

**How it works.** `final_prices()` depends only on the `apply()` interface. It does not need to know either concrete class.

## Quick Review: Common Traps

### Constructor and `__init__`

**Use.** Call the class to create an object and use `__init__` to establish its initial state.

**Difference.** `__init__` receives an already-created instance and must return `None`.

### Duck typing and ignoring types

**Use.** Depend on a small meaningful interface.

**Difference.** Duck typing does not mean every object is valid. An incompatible object fails when the required operation is missing or behaves differently.

# HTTP and Web APIs

## URLs, Requests, and Responses

### Learning goals

- Identify the components of a URL.
- Trace an HTTP request and response.
- Interpret status-code families and response bytes.

### Key ideas

A URL identifies a resource and describes how to reach it. For an HTTP URL, the scheme chooses the protocol, the host identifies the server, the optional port identifies the service, the path identifies a resource, and the query carries named parameters. These components have distinct jobs and should be constructed with URL tools rather than manual string concatenation.

HTTP is a request/response protocol. A client sends a method, target, headers, and sometimes a body. The server returns a status code, headers, and sometimes a body. A `GET` request asks for a representation without intending to modify server state. Status codes communicate broad outcomes: 2xx success, 3xx redirection, 4xx client-side problems, and 5xx server-side problems.

`urllib.request.urlopen()` hides the byte-level HTTP conversation, which is an example of abstraction: the caller still needs to understand URLs, status codes, headers, and encodings, but does not implement TCP or format an HTTP request manually.

Query values must be **URL encoded** because spaces and characters such as `&`, `=` and `?` have syntactic meanings. `urllib.parse.urlencode()` handles that representation. The server's response body is bytes; decode it according to the declared encoding or the API contract.

Network access belongs at an outer boundary of the application. Give it a timeout, handle HTTP and connection errors deliberately, and keep the downloaded representation separate from the code that interprets it.

### Example

```python
# Example: URLs, Requests, and Responses

from urllib.parse import urlencode

base = "https://api.example.test/search"
query = urlencode({"q": "Irvine weather", "units": "metric"})
url = f"{base}?{query}"
# Display the result so it can be checked.
print(url)
```

```text
https://api.example.test/search?q=Irvine+weather&units=metric
```

**How it works.** `urlencode()` protects the structure of the query by converting the space into `+` and separating fields with `&`.

## JSON and API Errors

### Learning goals

- Parse JSON without using `eval`.
- Validate the schema after parsing.
- Distinguish transport, HTTP, parsing, and schema failures.

### Key ideas

A web API offers structured operations intended for programs rather than pages intended for people. Many APIs represent data as JSON. JSON objects become Python dictionaries, arrays become lists, strings become strings, numbers become numbers, and `true`, `false`, and `null` become `True`, `False`, and `None`.

JSON is text, not a Python object and not executable code. Decode bytes to text, then use `json.loads()` to parse the text. Do not use `eval()` on untrusted data. Parsing proves that the body is valid JSON, but it does not prove that it has the shape your application expects. Validate required keys, value types, and allowed ranges.

Separate failures by boundary: transport failure, non-success HTTP status, invalid JSON, and valid JSON with an unexpected schema are different diagnoses. Converting all of them into one `None` value destroys information and leads to errors farther from the cause.

Let libraries implement detailed standards while retaining enough conceptual understanding to recognize representations and diagnose failures. You should recognize URL encoding and JSON structure, but use the standard library to implement the detailed rules.

### Example

```python
# Example: JSON and API Errors

import json

# Define read_temperature; its body runs when the function is called.
def read_temperature(body: str) -> float:
    data = json.loads(body)
    if not isinstance(data, dict) or "temperature" not in data:
        raise ValueError("API response has no temperature")
    value = data["temperature"]
    if not isinstance(value, (int, float)):
        raise TypeError("temperature must be numeric")
    return float(value)

sample = '{"city": "Irvine", "temperature": 21.5}'
# Display the result so it can be checked.
print(read_temperature(sample))
```

```text
21.5
```

**How it works.** Parsing and schema validation are separate steps. The function returns one useful application value instead of exposing the whole response to every caller.

## Quick Review: Common Traps

### HTTP success and valid JSON

**Use.** Check the status, parse the body, and validate its schema.

**Difference.** A successful HTTP response may contain invalid or unexpected data; an error response may still contain valid JSON.

### JSON object and Python dictionary

**Use.** Parse JSON text with `json.loads()`.

**Difference.** They look similar, but JSON uses different literals and is a data format, while a dictionary is a live Python object.

# Two-Dimensional Lists and Test-Driven Development

## Grids and Boundaries

### Learning goals

- Construct independent rows.
- Use one consistent coordinate convention.
- Centralize boundary checks for grid algorithms.

### Key ideas

Python variables refer to objects. Calling `id()` can demonstrate object identity, but most designs should ask the more meaningful question: are two names aliases for the same mutable object? This matters when building multidimensional lists.

A two-dimensional list is usually a list of row lists. The expression `grid[row][column]` first selects a row and then an element within it. Creating a grid with `[[0] * width] * height` repeats references to one row; changing one cell appears to change the same column in every row. A comprehension creates a distinct row each time.

Grid algorithms should make their coordinate conventions explicit. Decide whether a pair is `(row, column)` or `(x, y)`, and do not alternate between them. Centralize boundary checking in a helper so every algorithm agrees on which coordinates are legal.

Rectangular grids need an invariant: all rows should have the same length. Validate that assumption at the boundary where the grid enters the model. Neighbor algorithms can then use a fixed collection of direction offsets and filter out coordinates that cross an edge.

### Examples

```python
# Example: Grids and Boundaries

width = 3
height = 2
grid = [[0 for _ in range(width)] for _ in range(height)]
grid[0][1] = 7
# Display the result so it can be checked.
print(grid)
```

```text
[[0, 7, 0], [0, 0, 0]]
```

**How it works.** The inner comprehension runs separately for every row, producing two distinct lists.

```python
# Example: Grids and Boundaries

# Define neighbors; its body runs when the function is called.
def neighbors(grid, row, column):
    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    result = []
    # Repeat the indented body for the values or condition below.
    for row_change, column_change in offsets:
        new_row = row + row_change
        new_column = column + column_change
        if 0 <= new_row < len(grid) and 0 <= new_column < len(grid[0]):
            result.append((new_row, new_column))
    return result

print(neighbors([[0, 0, 0], [0, 0, 0]], 0, 1))
```

```text
[(1, 1), (0, 0), (0, 2)]
```

**How it works.** Each candidate is checked against both dimensions, so neighbors outside the top edge are excluded.

## Test-Driven Development

### Learning goals

- Follow red, green, and refactor in order.
- Write behavior-focused unit tests.
- Use test difficulty as feedback about design coupling.

### Key ideas

Test-driven development follows a short cycle: write a small failing test, implement the simplest change that makes it pass, then refactor while keeping the suite green. The test is written first so it influences the interface and proves it can fail for the missing behavior.

TDD is a design technique, not merely a way to accumulate tests. If a model is difficult to test without opening a window or connecting to a server, its responsibilities may be tangled. Separating the model from the view and external services allows deterministic tests and makes the production program easier to change.

`unittest.TestCase` supplies assertions such as `assertEqual`, `assertTrue`, `assertRaises`, and `assertAlmostEqual`. Use `setUp()` for fresh common state before each test, not for state shared and mutated across tests. Tests should be independent; their result must not depend on execution order.

Test observable behavior rather than private implementation details. A board test should verify moves and results, not the exact helper methods used internally. Refactoring can then change the implementation without rewriting the whole suite.

### Example

```python
# Example: Test-Driven Development

import unittest

# Define a new type named GridTests.
class GridTests(unittest.TestCase):
    # Define setUp; its body runs when the function is called.
    def setUp(self):
        self.grid = [[0, 0, 0], [0, 0, 0]]

    def test_middle_of_top_edge(self):
        self.assertEqual(
            {(1, 1), (0, 0), (0, 2)},
            set(neighbors(self.grid, 0, 1)),
        )

    def test_corner(self):
        self.assertEqual(
            {(1, 0), (0, 1)},
            set(neighbors(self.grid, 0, 0)),
        )
```

**How it works.** The corner and edge are separate boundary categories. Sets make the test independent of neighbor ordering when order is not part of the contract.

## Quick Review: Common Traps

### Repeating values and repeating references

**Use.** A comprehension creates independent mutable rows.

**Difference.** `[[0] * 3] * 2` repeats one row reference; it does not construct two independent rows.

### Test-first and test-after

**Use.** Write one failing behavior test before its implementation when practicing TDD.

**Difference.** Tests added afterward can verify code, but they did not influence the interface or prove they detect the original absence.

# Third-Party Libraries and Pygame

## Using Third-Party Packages

### Learning goals

- Create and activate a virtual environment.
- Install through the intended Python interpreter.
- Record dependencies without committing the environment.

### Key ideas

The standard library is extensive, but it cannot contain every specialized tool. A **third-party package** is distributed separately from Python and installed into an environment. Before adding one, determine that it solves a real need, inspect its documentation and maintenance status, and understand the new dependency your program acquires.

A virtual environment isolates one project's interpreter and installed packages from other projects. Create it with `python -m venv .venv`, activate it, and install packages through that interpreter with `python -m pip install package-name`. Using `python -m pip` reduces ambiguity about which Python installation receives the package.

Do not commit the `.venv` directory. Record dependencies in a file such as `requirements.txt` or a modern project configuration so another developer and the deployment environment can reproduce them. Import names and installation names are not always identical, so consult the package documentation.

Learning to use libraries is broader than memorizing one package. First understand the big-picture concepts, then use documentation and structured experiments to discover the details. A five-line experiment is often safer than guessing how an unfamiliar API behaves inside a large program.

### Example

```bash
# Example: Using Third-Party Packages

python -m venv .venv
source .venv/bin/activate
python -m pip install pygame-ce
python -m pip freeze > requirements.txt
```

```text
# A virtual environment is created and the installed versions are recorded.
```

**How it works.** Activation changes which interpreter and package directory the shell uses. The requirements file records versions, not the environment itself.

## Pygame Events and Sound

### Learning goals

- Trace every stage of a game loop.
- Separate model state from drawing.
- Compare event-based input with current key state.

### Key ideas

PyGame provides the pieces needed for a visual game: a display surface, events, drawing operations, timing, images, fonts, and sound. The central design is the **game loop**. Each iteration handles pending input, updates the model, draws the current state, updates the display, and uses a clock to limit the frame rate.

Every event queue must be serviced regularly. If one iteration performs a long calculation or blocking network request, the game cannot process input or redraw, so the window appears frozen. Frame rate and model speed are different ideas; time-based movement uses elapsed time so faster computers do not make the game move faster.

A surface is an image. The display surface is the image eventually shown in the window; other surfaces can hold images before they are drawn. Colors are commonly RGB tuples. Drawing changes pixels on a surface, while `pygame.display.flip()` makes the completed frame visible.

Keep the **model** independent of PyGame when possible. The model owns positions, rules, collisions, and scores. The view converts model coordinates into pixels and draws them. Fractional coordinates—values from 0 to 1—can express positions independently of the current window size, with conversion functions at the view boundary.

Keyboard input can be event-based for discrete presses or state-based for continuous movement. The mixer plays sound; initialize it and load resources once rather than during every frame.

### Example

```python
# Example: Pygame Events and Sound

import pygame

pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()
position = 20.0
running = True

# Repeat the indented body for the values or condition below.
while running:
    seconds = clock.tick(60) / 1000
    # Repeat the indented body for the values or condition below.
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    position = (position + 80 * seconds) % 640  # wrap at the right edge
    screen.fill((20, 24, 32))
    pygame.draw.circle(screen, (80, 200, 120), (int(position), 180), 15)
    pygame.display.flip()

pygame.quit()
```

```text
A window displays a green circle moving at approximately 80 pixels per second and wrapping to the left edge.
```

**How it works.** `tick(60)` limits the loop and reports elapsed milliseconds. Multiplying velocity by elapsed seconds makes motion depend on time rather than frame count.

## PyGame Design, Coordinates, Inputs, and Sound

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### The game-loop order

Each frame should process events, update the model, clear and draw the view, present the frame, and measure elapsed time. A long operation blocks input and drawing, which makes the window appear frozen.

### Model and view

- The model owns rules, positions, scores, collisions, and win conditions.
- The view owns surfaces, colors, fonts, images, sounds, and drawing.
- Keep PyGame objects out of the model when possible so model tests do not need a window.

### Fractional coordinates

Fractional coordinates describe positions from `0` to `1` independently of the current window size.

```python
# Example: Fractional coordinates

# Define to_pixel; its body runs when the function is called.
def to_pixel(position, size):
    x_fraction, y_fraction = position
    width, height = size
    return round(x_fraction * width), round(y_fraction * height)

# Display the result so it can be checked.
print(to_pixel((0.5, 0.25), (800, 600)))
```

```text
(400, 150)
```

### Two kinds of keyboard input

- `KEYDOWN` and `KEYUP` events describe transitions and suit one-time actions.
- `pygame.key.get_pressed()` reports current state and suits continuous movement.
- Convert mouse pixels into model coordinates before changing model state.

### Sound

Initialize the mixer and load resources once. Playing or loading a sound during every frame wastes work. Treat a missing resource as a clear startup error rather than allowing a later mysterious failure.

## Quick Review: Common Traps

### Package and virtual environment

**Use.** Install project dependencies inside an activated virtual environment.

**Difference.** The package is reusable code; the environment is an isolated place containing an interpreter and installed packages.

### Model update and drawing

**Use.** Update game state in the model, then draw a representation of that state.

**Difference.** Drawing a circle does not make it part of the game model; pixels alone do not store the rules or score.

# GUI Programming with Tkinter

## Widgets and Layout

### Learning goals

- Distinguish widget creation from layout.
- Use rows, columns, padding, and weights intentionally.
- Build complicated layouts from nested frames.

### Key ideas

`tkinter` is Python's interface to the Tk GUI toolkit. Creating `tkinter.Tk()` creates the main window. Calling `mainloop()` gives control to Tkinter's event loop, which watches for mouse, keyboard, window, and timer events. Unlike PyGame, you do not write the loop yourself; you construct widgets and register callbacks.

Widgets are interface components such as labels, buttons, entries, canvases, and frames. The `master` establishes the containment hierarchy. Configure stable options at construction and use methods such as `configure()` when state changes.

Creating a widget does not position it. A layout manager decides where it appears. `grid` arranges widgets in rows and columns. `row`, `column`, `rowspan`, and `columnspan` choose cells; `sticky` controls alignment; `padx` and `pady` add space. Row and column weights determine which parts grow when the window is resized.

Do not mix `pack` and `grid` inside the same parent. Nested frames allow different layout decisions at different levels. The important design is not a pile of coordinates but a hierarchy of containers whose resizing rules express intent.

### Example

```python
# Example: Widgets and Layout

import tkinter

window = tkinter.Tk()
window.title("Counter")

label = tkinter.Label(window, text="0", font=("Helvetica", 24))
button = tkinter.Button(window, text="Add one")

label.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
button.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
window.columnconfigure(0, weight=1)

window.mainloop()
```

```text
A resizable window appears with a label above an Add one button.
```

**How it works.** The widgets share the window as their parent. `grid` places them in two rows, while the column weight allows horizontal growth.

## Event-Driven Applications

### Learning goals

- Pass a callback instead of calling it during setup.
- Keep handlers short so the event loop remains responsive.
- Test application rules outside the GUI.

### Key ideas

In event-driven programming, your code does not determine the entire order of execution. It registers handlers, returns control to the framework, and runs again when an event occurs. A button's `command` receives a callable; write `command=self._increment`, not `command=self._increment()`, because calling it during setup would pass its result instead of the method.

Accessing `self._increment` creates a **bound method** that remembers the instance, which is why Tkinter can later call it without supplying `self`. Event bindings created with `bind()` usually pass an event object, while a button command normally passes no arguments.

Handlers must return quickly. A long download or loop blocks the event loop, preventing repainting and input. Short future work can be scheduled with `after()`. More advanced concurrent work must communicate results back to the GUI thread safely.

Separate the model from the view. The model should expose operations and observable state without importing Tkinter. The view translates user events into model operations and refreshes widgets from the result. This makes the rules testable with `unittest` without creating windows and lets the interface change without rewriting the core logic.

### Example

```python
# Example: Event-Driven Applications

import tkinter

# Define a new type named CounterModel.
class CounterModel:
    # Define __init__; its body runs when the function is called.
    def __init__(self):
        self._value = 0

    def increment(self):
        self._value += 1

    def value(self):
        return self._value

class CounterView:
    def __init__(self, window, model):
        self._model = model
        self._label = tkinter.Label(window, text="0", font=("Helvetica", 24))
        self._label.grid(row=0, column=0)
        tkinter.Button(window, text="Add one", command=self._increment).grid(row=1, column=0)

    def _increment(self):
        self._model.increment()
        self._label.configure(text=str(self._model.value()))

window = tkinter.Tk()
CounterView(window, CounterModel())
window.mainloop()
```

```text
Each click increases the number displayed in the window by one.
```

**How it works.** Tkinter stores the bound `_increment` method and invokes it after a click. The handler updates the model first and then refreshes the view.

## Tkinter Application Design and Testing

### Learning goals

- Define the concept in plain language before using its syntax.
- Trace a small example one operation at a time.
- Recognize a common mistake and explain why it fails.

### Event-driven control flow

Tkinter owns the event loop. Application code creates widgets and registers callbacks that Tkinter calls later.

- `command=handler` passes a callable.
- `command=handler()` calls immediately and passes its result.
- A button command normally receives no event argument.
- A function registered with `bind()` normally receives an event object.

### Model/view separation

- The model owns application rules and durable state.
- The view owns widgets, layout, user-event translation, and presentation.
- A callback changes the model and then refreshes the view.
- The model should be testable without creating a window.

### A testable model

```python
# Example: A testable model

# Define a new type named CounterModel.
class CounterModel:
    # Define __init__; its body runs when the function is called.
    def __init__(self):
        self._value = 0

    def increment(self):
        self._value += 1

    def value(self):
        return self._value
```

```python
# Example: A testable model

import unittest

# Define a new type named CounterModelTests.
class CounterModelTests(unittest.TestCase):
    # Define test_increment_adds_one; its body runs when the function is called.
    def test_increment_adds_one(self):
        model = CounterModel()
        model.increment()
        self.assertEqual(1, model.value())
```

The test creates no Tkinter window because the model has no GUI dependency.

## Quick Review: Common Traps

### Callback and callback result

**Use.** Pass a function or bound method when the framework should call it later.

**Difference.** `command=handler` passes the callable; `command=handler()` calls it immediately and passes its return value.

### Model and view

**Use.** Put rules and durable state in the model; put widgets and screen conversion in the view.

**Difference.** The model answers what the application means. The view answers how that meaning is displayed and manipulated.
