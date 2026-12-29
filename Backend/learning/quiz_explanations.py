"""Explanations for the seeded multiple-choice questions, used after grading."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def explanations():
    path = Path(__file__).parent / "course_content" / "quiz_explanations.json"
    return json.loads(path.read_text(encoding="utf-8"))


def explanation_for(prompt, correct_choices):
    entry = explanations().get(prompt)
    if entry and correct_choices == [entry["answer"]]:
        return entry["explanation"]
    # A manually edited question must not inherit a stale explanation.
    return ""

@lru_cache(maxsize=1)
def coding_explanations():
    path = Path(__file__).parent / "course_content" / "coding_solution_explanations.json"
    return json.loads(path.read_text(encoding="utf-8"))


def coding_explanation_for(prompt, solution):
    entry = coding_explanations().get(prompt)
    if entry and entry["solution_sha256"] == hashlib.sha256(solution.encode()).hexdigest():
        return entry["explanation"]
    return ""
