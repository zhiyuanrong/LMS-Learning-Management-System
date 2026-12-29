import hashlib
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from learning.code_grader import build_program
from learning.models import Choice, Course, LessonProgress, LessonSection, Quiz, Questions, QuizCompletion

CONTENT = Path(__file__).parent / "course_content"
BANK = json.loads((CONTENT / "lesson_quizzes.json").read_text(encoding="utf-8"))
FENCES = re.compile(r"^```(python|text)\n(.*?)^```[ \t]*$", re.M | re.S)


def run(source, files=None):
    with tempfile.TemporaryDirectory() as directory:
        for name, content in (files or {}).items():
            (Path(directory) / name).write_text(content)
        return subprocess.run([sys.executable, "-B", "-c", source], cwd=directory,
                              capture_output=True, text=True, timeout=5, check=False)


class CurriculumAuditTests(SimpleTestCase):
    def test_all_quiz_answers_and_explanations(self):
        mc = json.loads((CONTENT / "quiz_explanations.json").read_text())
        coding = json.loads((CONTENT / "coding_solution_explanations.json").read_text())
        counts = Counter()
        for course, lessons in BANK.items():
            for lesson, questions in lessons.items():
                self.assertEqual(len(questions), 11)
                for q in questions:
                    counts[q["kind"]] += 1
                    with self.subTest(course=course, lesson=lesson, prompt=q["prompt"]):
                        if q["kind"] == "mc":
                            self.assertEqual(len(set(q["choices"])), 4)
                            self.assertEqual(mc[q["prompt"]]["answer"], q["choices"][q["correct"] - 1])
                        else:
                            self.assertEqual(coding[q["prompt"]]["solution_sha256"],
                                             hashlib.sha256(q["solution"].encode()).hexdigest())
                            compile(q["starter_code"], "<starter>", "exec")
                            r = run(build_program(q["solution"], q["tests"]))
                            self.assertEqual((r.returncode, r.stdout.strip()), (0, "LMS_CHECKS_PASSED"), r.stderr)
        self.assertEqual(counts, {"mc": 200, "coding": 75})

    def test_known_incomplete_solutions_are_rejected(self):
        cases = [
            ("31", 1, 9, "print(28)"),
            ("31", 1, 10, 'print("bird", 3)'),
            ("31", 2, 9, 'print(3,6,9,12,15,sep="\\n")'),
            ("31", 2, 11, 'for c in "aBcD":\n    if c.isupper(): print(c,end=" ")'),
            ("31", 4, 10, "def above_limit(values,limit): return [v for v in values if v>limit]"),
            ("32", 1, 10, 'from pathlib import Path\ndef read_or_empty(path):\n    try: return Path(path).read_text(encoding="utf-8")\n    except OSError: return ""'),
            ("32", 2, 9, "import math\ndef factorial(n): return math.factorial(n)"),
            ("32", 2, 11, 'def main(): print("ready")\nmain()'),
            ("33", 1, 10, "def multiply(a,b): return a*b\nprint(12)"),
            ("33", 6, 10, "def positives(values): return [v for v in values if v>0]\ndef squares(values): return [v*v for v in values]"),
            ("33", 8, 10, "import math\ndef factorial(n): return math.factorial(n)"),
            ("33", 10, 11, "class CountCalls:\n    def __init__(self,f): self.f=f; self.count=0\n    def __call__(self,*a,**k):\n        r=self.f(*a,**k)\n        self.count+=1\n        return r"),
            ("33", 4, 11, 'sql="CREATE TABLE enrollment(student_id INTEGER REFERENCES student(id),course_id INTEGER REFERENCES course(id),PRIMARY KEY(student_id,course_id));"'),
        ]
        for c, lesson, index, code in cases:
            with self.subTest(c=c,lesson=lesson,index=index):
                q = list(BANK[c].values())[lesson-1][index-1]
                r = run(build_program(code,q["tests"]))
                self.assertNotEqual((r.returncode,r.stdout.strip()),(0,"LMS_CHECKS_PASSED"))

    def test_course_examples_syntax_and_documented_stdout(self):
        checked = 0
        for course in (31, 32, 33):
            lessons = import_module(f"learning.management.commands.load_ics{course}").read_lessons()
            for lesson, sections in lessons:
                for section, body in sections:
                    blocks = list(FENCES.finditer(body))
                    for i, block in enumerate(blocks):
                        if block[1] != "python":
                            continue
                        code = block[2]
                        with self.subTest(course=course,lesson=lesson,section=section,code=code[:60]):
                            compile(code,"<course example>","exec")
                            if i+1 >= len(blocks) or blocks[i+1][1] != "text":
                                continue
                            if re.search(r"^#{1,6} ",body[block.end():blocks[i+1].start()],re.M):
                                continue
                            # UI/network demos are separately presented and need a display or socket.
                            if re.search(r"\b(import pygame|import tkinter|import socket)\b",code):
                                continue
                            files = {"prices.py": next(x[2] for x in blocks if x[2].startswith("# prices.py\n"))} if code.startswith("# receipt.py\n") else None
                            r=run(code,files)
                            self.assertEqual(r.returncode,0,r.stderr)
                            self.assertEqual(r.stdout.rstrip("\n"),blocks[i+1][2].rstrip("\n"))
                            checked+=1
        self.assertGreaterEqual(checked,240)


class AuditMigrationTests(TestCase):
    def test_migration_preserves_existing_ids_and_progress(self):
        for c in (31,32,33):
            call_command(f"load_ics{c}",verbosity=0)
        call_command("seed_quizzes",verbosity=0)
        user=get_user_model().objects.create_user(username="audit-student")
        section=LessonSection.objects.first()
        quiz=Quiz.objects.first()
        LessonProgress.objects.create(user=user,section=section)
        completion=QuizCompletion.objects.create(user=user,quiz=quiz)
        models=(LessonSection,Questions,Choice,Quiz,LessonProgress,QuizCompletion)
        before={m:list(m.objects.order_by("pk").values_list("pk",flat=True)) for m in models}
        for record in json.loads((CONTENT/"audit_section_updates_v3.json").read_text()):
            target=LessonSection.objects.get(lesson__course__course_code__iregex=rf"^ics\s*{record['course'][3:]}$",
                                             lesson__lesson_name=record["lesson"],title=record["section"])
            target.text=record["old"]
            target.save(update_fields=["text"])
        for record in json.loads((CONTENT/"audit_quiz_updates_v3.json").read_text()):
            target=Questions.objects.get(quiz__lesson__course__course_code__iregex=rf"^ics\s*{record['course'][3:]}$",
                                          quiz__lesson__lesson_name=record["lesson"],position=record["position"])
            target.prompt=record["old"]["prompt"]
            target.reference_solution=record["old"]["solution"]
            target.test_code=record["old"]["tests"]
            target.save()
        migrate=import_module("learning.migrations.0013_course_quiz_audit").apply_audit
        for _ in range(2):
            migrate(apps,SimpleNamespace(connection=connection))
        for model,ids in before.items():
            self.assertEqual(list(model.objects.order_by("pk").values_list("pk",flat=True)),ids)
        self.assertTrue(QuizCompletion.objects.filter(pk=completion.pk).exists())
        for c,lessons in BANK.items():
            for l,questions in lessons.items():
                qset=Questions.objects.filter(quiz__lesson__course__course_code__iregex=rf"^ics\s*{c}$",quiz__lesson__lesson_name=l)
                for actual,expected in zip(qset.order_by("position"),questions,strict=True):
                    self.assertEqual(actual.prompt,expected["prompt"])
                    self.assertEqual(actual.test_code,expected.get("tests",""))
        for record in json.loads((CONTENT/"audit_section_updates_v3.json").read_text()):
            target=LessonSection.objects.get(lesson__course__course_code__iregex=rf"^ics\s*{record['course'][3:]}$",
                                             lesson__lesson_name=record["lesson"],title=record["section"])
            self.assertEqual(target.text,record["new"])

    def test_choice_display_order_does_not_change_grading_ids(self):
        course=Course.objects.create(course_code="ICS 31",course_name="Python")
        lesson=course.lessons.create(lesson_name="Shuffle")
        quiz=Quiz.objects.create(lesson=lesson,title="Quiz")
        question=Questions.objects.create(quiz=quiz,prompt="Select 1",position=1)
        a=Choice.objects.create(question=question,prompt="1",position=1,is_correct=True)
        b=Choice.objects.create(question=question,prompt="2",position=2)
        user=get_user_model().objects.create_user(username="shuffle-student")
        self.client.force_login(user)
        url=reverse("lesson-quiz",args=[quiz.pk])
        with patch("learning.lesson_progress_views.random.SystemRandom.shuffle",side_effect=lambda choices: choices.reverse()):
            response=self.client.get(url).json()
        self.assertEqual([c["id"] for c in response["questions"][0]["choices"]],[b.pk,a.pk])
        result=self.client.post(url,json.dumps({str(question.pk):str(a.pk)}),content_type="application/json").json()
        self.assertEqual(result["correct"],1)
        self.assertEqual(result["question_results"][0]["correct_choice_ids"],[a.pk])
