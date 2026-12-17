from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Max

from learning.models import Course, LessonSection


OUTLINE = (
    ("Python Fundamentals", (
        ("Getting Started with Python", "Run a Python script and assign values to variables."),
        ("Expressions and Operators", "Evaluate arithmetic, comparisons, and Boolean expressions using operator precedence."),
        ("Strings and Lists", "Access and slice sequences, find their length, and update lists."),
        ("Printing and Conditionals", "Display values with print() and use an if statement to decide what runs."),
        ("Introduction to Loops", "Repeat work with for, while, and range()."),
    )),
    ("Python Data Types", (
        ("Numbers and Booleans", "Distinguish integers, floating-point numbers, and Boolean values."),
        ("Strings and Type Checking", "Recognize strings and inspect a value with type()."),
        ("Type Conversion", "Convert between types with int(), float(), and str(). Compare 3 + 2 with '3' + '2'."),
    )),
    ("Functions, Tuples, and Control Flow", (
        ("Defining and Calling Functions", "Define functions, call them, and return results."),
        ("Tuples and Named Tuples", "Group related values and access them by position or field name."),
        ("Passing Arguments", "Match arguments to parameters and trace what changes when a function receives a mutable object."),
        ("Multiway Conditionals", "Use if, elif, and else to choose between multiple cases."),
        ("Common Loop Patterns", "Count, accumulate, filter, and find a minimum or maximum."),
    )),
    ("Designing, Debugging, and Testing Programs", (
        ("When to Use Functions", "Break a problem into tasks with clear inputs and outputs."),
        ("Debugging", "Reproduce a bug and trace values to find where execution first differs from what you expect."),
        ("Testing", "Check normal cases, boundary cases, and expected failures."),
        ("Organizing a Program", "Separate input and output from the logic that processes data."),
    )),
    ("Strings, Files, and Dictionaries", (
        ("String Methods", "Clean and split text with methods such as strip(), split(), and replace()."),
        ("Reading and Writing Text Files", "Use a with block to open a file and read or write its contents."),
        ("Dictionaries", "Look up, insert, and update key-value pairs, and count occurrences."),
    )),
    ("Namespaces, Classes, and Advanced Topics", (
        ("Names and Scope", "Distinguish names defined inside a function from names defined at module level."),
        ("Modules and Imports", "Split code into modules and import functions and other names."),
        ("Defining Classes", "Create instances and give them attributes and methods."),
        ("Exceptions", "Recognize common exceptions and handle specific failures with try and except."),
        ("Recursion", "Identify a base case and reduce the problem on each recursive call."),
        ("Formatted Output and Regular Expressions", "Format values with f-strings and match patterns in text with re."),
    )),
)


class Command(BaseCommand):
    help = "Add the ICS 31 lesson outline while preserving existing content."

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            course = Course.objects.select_for_update().get(course_code__iregex=r"^ics\s*31$")
        except Course.DoesNotExist:
            course, _ = Course.objects.get_or_create(
                course_code="ICS 31", defaults={"course_name": "Introduction to Programming"}
            )
        except Course.MultipleObjectsReturned as error:
            raise CommandError("Multiple courses match ICS 31. Resolve them before importing.") from error

        for lesson_name, sections in OUTLINE:
            lesson = course.lessons.filter(lesson_name=lesson_name).order_by("pk").first()
            if lesson is None and lesson_name == OUTLINE[0][0]:
                lesson = course.lessons.filter(lesson_name__iexact="Variables").order_by("pk").first()
                if lesson is not None:
                    lesson.lesson_name = lesson_name
                    lesson.save(update_fields=["lesson_name"])
            if lesson is None:
                lesson = course.lessons.create(lesson_name=lesson_name)

            position = lesson.sections.aggregate(last=Max("position"))["last"] or 0
            if lesson_name == "Python Data Types":
                previous_topics = LessonSection.objects.filter(
                    lesson__course=course, lesson__lesson_name=OUTLINE[0][0], title="Python Data Types"
                ).order_by("position", "pk")
                for topic in previous_topics:
                    position += 1
                    topic.lesson = lesson
                    topic.position = position
                    topic.save(update_fields=["lesson", "position"])
            titles = set(lesson.sections.values_list("title", flat=True))
            for title, text in sections:
                if title not in titles:
                    position += 1
                    lesson.sections.create(title=title, text=text, position=position)

        self.stdout.write(self.style.SUCCESS("ICS 31 lesson outline is ready."))
