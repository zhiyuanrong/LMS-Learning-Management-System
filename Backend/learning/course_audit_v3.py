"""Corrections to older worked examples, without modifying migration 0011's data."""

OLD_TRACE = '''def fib(n):
    print(n, end=" ")
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

answer = fib(3)
print()
print(answer)'''

NEW_TRACE = '''calls = []

def fib(n):
    calls.append(n)
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

answer = fib(3)
print(*calls)
print(answer)'''


def correct_walkthrough(text):
    return text.replace(OLD_TRACE, NEW_TRACE)


def apply_audit_v3(lessons):
    return [(lesson, [(section, correct_walkthrough(text)) for section, text in sections])
            for lesson, sections in lessons]
