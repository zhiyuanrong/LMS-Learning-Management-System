"""Version-one worked examples, shared by the data migration and course loaders.

Keep the versioned JSON unchanged once migration 0011 has shipped. Later
content revisions should use a new version so historical migrations remain
reproducible.
"""
import json
from pathlib import Path

CONTENT_PATH = Path(__file__).resolve().parent / "course_content" / "execution_walkthroughs_v1.json"
QUICK_REVIEW = "## Quick Review: Common Traps"


def walkthroughs_v1():
    records = json.loads(CONTENT_PATH.read_text(encoding="utf-8"))
    return {
        (record["course"], record["lesson"], record["section"]): record["body"]
        for record in records
    }


def append_walkthrough_v1(text, body):
    # Use the first exact worked-example heading as an idempotence marker.
    # Preserve the original text and leave the end-of-lesson review last.
    heading = body.splitlines()[0]
    if heading in text.splitlines():
        return text
    before, separator, after = text.partition(QUICK_REVIEW)
    result = "\n\n".join(part for part in (before.rstrip(), body) if part)
    if separator:
        result += "\n\n" + separator + after
    return result


def add_walkthroughs_v1(course, lessons):
    examples = walkthroughs_v1()
    return [
        (lesson, [
            (section, append_walkthrough_v1(text, examples[course, lesson, section])
             if (course, lesson, section) in examples else text)
            for section, text in sections
        ])
        for lesson, sections in lessons
    ]
