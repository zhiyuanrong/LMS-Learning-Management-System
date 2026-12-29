"""Send untrusted submissions to a dedicated, configured worker service.

Student code is NEVER executed by the Django process.
"""
import base64
import json
import os
import urllib.error
import urllib.request


class GraderUnavailable(Exception):
    pass


MAX_CODE_LENGTH = 12_000
HARNESS = """
import ast, contextlib, io, sqlite3, tempfile
from pathlib import Path

def raises(expected, operation):
    try:
        operation()
    except expected:
        return
    raise AssertionError("expected exception")

def fail_with(manager):
    with manager:
        raise ValueError("intentional")


def has_recursive_function(tree, tail=False):
    # A recursive helper is equally valid as a directly recursive public function.
    for function in ast.walk(tree):
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for node in ast.walk(function):
            if tail:
                if not isinstance(node, ast.Return):
                    continue
                node = node.value
                # A conditional expression may put the recursive call in either
                # return branch without adding work after the recursive call.
                candidates = [node]
                while candidates:
                    candidate = candidates.pop()
                    if isinstance(candidate, ast.IfExp):
                        candidates.extend((candidate.body, candidate.orelse))
                    elif isinstance(candidate, ast.Call) and isinstance(candidate.func, ast.Name) and candidate.func.id == function.name:
                        return True
                continue
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == function.name:
                return True
    return False

def run_as_import(source):
    imported = {"__name__": "lms_student_import"}
    captured = io.StringIO()
    with contextlib.redirect_stdout(captured):
        exec(compile(source, "<import check>", "exec"), imported)
    return captured.getvalue()

with tempfile.TemporaryDirectory() as sandbox_dir:
    root = Path(sandbox_dir)
    serial = 0
    def make_dir():
        global serial
        serial += 1
        p = root / str(serial)
        p.mkdir()
        return p
    def make_file(text):
        p = make_dir() / "data.txt"
        p.write_text(text, encoding="utf-8")
        return p

    student_ns = {"__name__": "__main__"}
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        exec(compile(STUDENT_CODE, "<submission>", "exec"), student_ns)
    scope = dict(student_ns)
    scope.update(ns=student_ns, output=buffer.getvalue(), raises=raises,
                 fail_with=fail_with, make_dir=make_dir, make_file=make_file,
                 io=io, contextlib=contextlib, sqlite3=sqlite3, ast=ast,
                 student_source=STUDENT_CODE, student_tree=ast.parse(STUDENT_CODE),
                 has_recursive_function=has_recursive_function, run_as_import=run_as_import)
    exec(compile(TEST_CODE, "<checks>", "exec"), scope)
print("LMS_CHECKS_PASSED")
"""


def build_program(source, tests):
    # This program is data sent to a separate worker, not executed locally.
    return f"STUDENT_CODE = {source!r}\nTEST_CODE = {tests!r}\n" + HARNESS


def grade_docker(source, tests, base):
    token = os.environ.get("LMS_GRADER_TOKEN", "")
    if len(token) < 32:
        raise GraderUnavailable("Docker grader authentication is not configured.")
    request = urllib.request.Request(
        base + "/grade",
        data=json.dumps({"program": build_program(source, tests)}).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + token},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            passed = json.loads(response.read(4096))["passed"]
        if type(passed) is not bool:
            raise ValueError("Invalid grading response")
        return passed
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise GraderUnavailable("Docker grading service unavailable. Try again later.") from exc


def grade_source(source, tests):
    docker_url = os.environ.get("LMS_DOCKER_GRADER_URL", "").rstrip("/")
    if docker_url:
        return grade_docker(source, tests, docker_url)
    base = os.environ.get("JUDGE0_URL", "").rstrip("/")
    if not base:
        raise GraderUnavailable("Code grading is not configured.")
    try:
        language_id = int(os.environ.get("JUDGE0_PYTHON_LANGUAGE_ID", "71"))
    except ValueError as exc:
        raise GraderUnavailable("Invalid Python runner configuration.") from exc

    def encode(value):
        return base64.b64encode(value.encode("utf-8")).decode("ascii")

    payload = {
        "source_code": encode(build_program(source, tests)),
        "language_id": language_id,
        "stdin": encode(""),
        "expected_output": encode("LMS_CHECKS_PASSED\n"),
        "cpu_time_limit": 2,
        "wall_time_limit": 4,
        "memory_limit": 128000,
        "max_file_size": 256,
        "max_processes_and_or_threads": 8,
        "enable_network": False,
    }
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token := os.environ.get("JUDGE0_AUTH_TOKEN"):
        headers["X-Auth-Token"] = token
    if key := os.environ.get("JUDGE0_RAPIDAPI_KEY"):
        headers["X-RapidAPI-Key"] = key
        headers["X-RapidAPI-Host"] = os.environ.get("JUDGE0_RAPIDAPI_HOST", "judge0-ce.p.rapidapi.com")
    request = urllib.request.Request(
        base + "/submissions?base64_encoded=true&wait=true&fields=status",
        data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            status = json.loads(response.read(65536))["status"]["id"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise GraderUnavailable("Code grading service unavailable. Try again later.") from exc
    if status == 3:
        return True
    if status in (4, 5, 6, 7, 8, 9, 10, 11, 12):
        return False
    raise GraderUnavailable("Code grading service did not finish. Try again later.")
