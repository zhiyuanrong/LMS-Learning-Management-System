"""Version-two worked examples; keep immutable for migration 0012."""
import json
from collections import defaultdict
from pathlib import Path

from .course_walkthroughs import append_walkthrough_v1

CONTENT_PATH = Path(__file__).parent / "course_content" / "execution_walkthroughs_v2.json"


def walkthroughs_v2():
    examples = defaultdict(list)
    for record in json.loads(CONTENT_PATH.read_text(encoding="utf-8")):
        key = (record["course"], record["lesson"], record["section"])
        examples[key].append(record["body"])
    return dict(examples)


def append_examples(text, examples):
    for body in examples:
        text = append_walkthrough_v1(text, body)
    return text


def add_walkthroughs_v2(course, lessons):
    examples = walkthroughs_v2()
    return [
        (lesson, [(section, append_examples(text, examples.get((course, lesson, section), [])))
                  for section, text in sections])
        for lesson, sections in lessons
    ]
