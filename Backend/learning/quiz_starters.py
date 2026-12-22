import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _starters():
    bank = json.loads((Path(__file__).parent / "course_content" / "lesson_quizzes.json").read_text(encoding="utf-8"))
    return {
        q["prompt"]: q["starter_code"]
        for lessons in bank.values()
        for questions in lessons.values()
        for q in questions
        if q["kind"] == "coding" and "starter_code" in q
    }


def starter_for(prompt):
    return _starters().get(prompt, "# Write your code here")
