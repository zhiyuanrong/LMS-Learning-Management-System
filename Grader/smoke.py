"""Opt-in integration check: runs only trusted examples and reference solutions."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))
from learning.code_grader import build_program
from server import grade

runtime = os.environ.get("LMS_GRADER_RUNTIME", "runc")
assert grade(build_program("def f(): return 4", "assert f() == 4"), runtime)
assert not grade(build_program("def f(): return 0", "assert f() == 4"), runtime)
assert not grade(build_program("while True: pass", "assert True"), runtime)
assert not grade(build_program("raise SyntaxError()", "assert True"), runtime)
assert not grade(build_program("import os\nos.write(1, b'x' * 20000)", "assert True"), runtime)
bank = json.loads((ROOT / "Backend/learning/course_content/lesson_quizzes.json").read_text())
count = 0
for course, lessons in bank.items():
    for lesson, questions in lessons.items():
        for question in questions:
            if question["kind"] == "coding":
                assert grade(build_program(question["solution"], question["tests"]), runtime), (course, lesson, question["prompt"])
                count += 1
print(f"Passed smoke checks and {count} reference solutions.")
