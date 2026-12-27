"""Opt-in integration check: runs only trusted examples and reference solutions."""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Backend"))
from learning.code_grader import build_program, grade_source
from server import grade


# Linux may expose inactive tunnel interfaces even with Docker --network none.
# Inspect interfaces in the container's own network namespace, not every sysfs entry.
NETWORK_SOURCE = """import socket
from pathlib import Path

def network_isolated():
    names = {name for _, name in socket.if_nameindex()}
    if "lo" not in names:
        return False
    for name in names - {"lo"}:
        flags = int((Path("/sys/class/net") / name / "flags").read_text().strip(), 16)
        if flags & 1:  # IFF_UP: non-loopback interfaces must be down
            return False
    if len(Path("/proc/net/route").read_text().splitlines()) != 1:
        return False
    ipv6 = Path("/proc/net/ipv6_route")
    if ipv6.exists() and any(line.split()[-1] != "lo" for line in ipv6.read_text().splitlines() if line.strip()):
        return False
    return True
"""


def run_smoke(quick=False, http=False):
    runtime = os.environ.get("LMS_GRADER_RUNTIME", "runc")
    if http and not os.environ.get("LMS_DOCKER_GRADER_URL"):
        raise SystemExit("Set LMS_DOCKER_GRADER_URL or run sh Grader/dev.sh smoke.")

    def check(source, tests):
        # HTTP mode exercises the exact same client path used by Django.
        if http:
            return grade_source(source, tests)
        return grade(build_program(source, tests), runtime)

    cases = [
        ("correct answer", "def f(): return 4", "assert f() == 4", True),
        ("wrong answer", "def f(): return 0", "assert f() == 4", False),
        ("time limit", "while True: pass", "assert True", False),
        ("Python error", "raise SyntaxError()", "assert True", False),
        ("output limit", "import os\nos.write(1, b'x' * 20000)", "assert True", False),
        ("network interface isolation", NETWORK_SOURCE, "assert network_isolated()", True),
    ]
    for name, source, tests, expected in cases:
        actual = check(source, tests)
        if actual is not expected:
            raise AssertionError(f"{name}: expected {expected}, got {actual}")
        print(f"PASS: {name}", flush=True)

    if quick:
        print("Passed quick smoke checks.", flush=True)
        return

    bank = json.loads((ROOT / "Backend/learning/course_content/lesson_quizzes.json").read_text())
    count = 0
    for course, lessons in bank.items():
        for lesson, questions in lessons.items():
            for question in questions:
                if question["kind"] == "coding":
                    if not check(question["solution"], question["tests"]):
                        raise AssertionError((course, lesson, question["prompt"]))
                    count += 1
    print(f"Passed smoke checks and {count} reference solutions.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="Only run the six basic smoke checks.")
    parser.add_argument("--http", action="store_true", help="Use the running worker through Django's grading client.")
    args = parser.parse_args()
    run_smoke(quick=args.quick, http=args.http)
