"""Section-specific emphasis for the existing ICS 31–33 curriculum.

Keep this version stable: the data migration uses it to revise formatting only.
Fenced examples, expected output and heading text are never rewritten.
"""
from functools import lru_cache
from pathlib import Path
import re


TERMS_PATH = Path(__file__).resolve().parent / "course_content" / "highlight_terms_v4.txt"

# Match the renderer's legacy bold grammar, but recognize highlighted inline code
# first so Python's ** operator and **kwargs stay literal inside code.
INLINE = re.compile(
    r"\*\*`[^`\n]+`\*\*|`[^`\n]+`|"
    r"(?<![\w)\]}*])\*\*(?![\s*])[^*\n]+?(?<![\s*])\*\*(?![\w*])"
)
# These words often have a non-programming meaning in ordinary English. Emphasize
# them only when the author presents them as inline code or in a specific phrase.
CODE_ONLY = {
    "and", "or", "not", "with", "try", "except", "else", "finally", "import",
    "if", "for", "while", "print",
    "return", "def", "global", "nonlocal", "key", "object", "unique",
    "red", "green", "half", "independently", "operation", "input", "render",
    "update", "play", "start", "stop", "map", "reduce", "class", "name",
    "r", "w", "a", "rb", "wb", "d", "b", "x", "f", "e",
}
CASE_SENSITIVE = {"True", "False", "None", "Exception", "GET", "POST", "NULL",
                  "SELECT", "INSERT", "UPDATE", "DELETE", "WHERE", "JOIN"}


@lru_cache(maxsize=1)
def section_terms():
    rules = {}
    course = None
    for line in TERMS_PATH.read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            course = line[1:-1]
        elif line.strip():
            title, *terms = (part.replace("\x00", "|") for part in line.replace(r"\|", "\x00").split("|"))
            rules[course, title] = tuple(dict.fromkeys(terms))
    return rules


def _numeric_power(line, match):
    value = match.group()
    return (value.startswith("**") and re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value[2:-2])
            and re.search(r"[\d)\]}]\s*$", line[:match.start()])
            and re.match(r"\s*[+-]?\d", line[match.end():]))


def _remove_marks(line):
    def remove(match):
        value = match.group()
        if value.startswith("**") and not _numeric_power(line, match):
            return value[2:-2]
        return value
    return INLINE.sub(remove, line)


def strip_highlights(text):
    """Remove emphasis without changing code, including exponentiation."""
    return _map_prose(text, _remove_marks)


def _map_prose(text, fn):
    in_fence = False
    lines = []
    for line in text.splitlines(keepends=True):
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
        elif not in_fence:
            line = fn(line)
        lines.append(line)
    return "".join(lines)


@lru_cache(maxsize=None)
def _plain_pattern(terms):
    choices = []
    for term in sorted(terms, key=len, reverse=True):
        if term in CODE_ONLY or "*" in term or not any(c.isalnum() for c in term) or len(term) == 1:
            continue
        expr = re.escape(term)
        choices.append(expr if term in CASE_SENSITIVE else f"(?i:{expr})")
    return re.compile(r"(?<![\w])(?:" + "|".join(choices) + r")(?![\w])")


def highlight_section(course, title, text):
    terms = section_terms().get((course, title))
    if not terms:
        return text
    lookup = {term if term in CASE_SENSITIVE else term.casefold() for term in terms}
    pattern = _plain_pattern(terms)
    seen = set()
    learning_goals = False

    def format_line(line):
        nonlocal learning_goals
        line = _remove_marks(line)
        # Headings and generic objectives already have visual hierarchy.
        if re.match(r"^#{1,6} ", line):
            learning_goals = line.strip().endswith("Learning goals")
            if line.startswith("## Quick Review:"):
                seen.clear()
            return line
        if learning_goals or not line.strip():
            return line

        def emphasize(value):
            key = value if value in CASE_SENSITIVE else value.casefold()
            if key in seen:
                return False
            seen.add(key)
            return True

        def plain(part):
            return pattern.sub(
                lambda m: f"**{m.group()}**" if emphasize(m.group()) else m.group(),
                part,
            )

        # Inline code is indivisible: don't highlight arbitrary variable names
        # or fragments inside expressions. Only mark the complete selected API.
        result = []
        end = 0
        for match in re.finditer(r"`[^`\n]+`", line):
            result.append(plain(line[end:match.start()]))
            value = match.group()[1:-1]
            key = value if value in CASE_SENSITIVE else value.casefold()
            result.append(f"**{match.group()}**" if key in lookup and emphasize(value)
                          else match.group())
            end = match.end()
        result.append(plain(line[end:]))
        return "".join(result)

    return _map_prose(text, format_line)


def highlight_lessons(course, lessons):
    return [(name, [(title, highlight_section(course, title, body))
                    for title, body in sections]) for name, sections in lessons]
