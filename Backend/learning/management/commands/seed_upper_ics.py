from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Max

from learning.models import Course


ICS33 = (
    ("Modules and Namespaces", (
        ("Name Lookup and Scope", "Trace which scope supplies a name when Python evaluates an expression."),
        ("Imports and Module Loading", "Compare importing a module with importing a name from that module."),
    )),
    ("Objects, Function Parameters, and Context Managers", (
        ("Classes and Objects", "Distinguish instance state from attributes shared by a class."),
        ("Function Parameters", "Trace how positional and keyword arguments bind to parameters."),
        ("Context Managers", "Use with to define when a resource is acquired and released."),
    )),
    ("Asymptotic Analysis and Searching", (
        ("Growth Rates", "Compare how the work done by different algorithms grows as inputs get larger."),
        ("Linear and Binary Search", "Trace both search algorithms and identify when binary search applies."),
    )),
    ("Databases and SQLite", (
        ("Tables and Keys", "Model records and relationships with tables, primary keys, and foreign keys."),
        ("SQL from Python", "Query and update SQLite using parameterized commands."),
    )),
    ("Comprehensions and Iteration", (
        ("Comprehensions", "Build lists, sets, and dictionaries from existing iterables."),
        ("Iterables and Iterators", "Trace how iter() and next() work together in a for loop."),
    )),
    ("Generators and Lazy Evaluation", (
        ("Yield and Generator Expressions", "Produce values when requested and trace where execution resumes."),
        ("Combining Generators", "Connect generators so each one handles a separate step."),
    )),
    ("Python's Data Model and Inheritance", (
        ("Special Methods and Hashing", "Connect Python operations such as comparison and hashing to special methods."),
        ("Inheritance and Method Resolution", "Trace which implementation Python chooses in a class hierarchy."),
    )),
    ("Recursion and Memoization", (
        ("Recursive Calls and Runtime", "Trace direct and mutual recursion and estimate the work done."),
        ("Memoization", "Cache results to avoid solving the same subproblem repeatedly."),
    )),
    ("Functional Programming", (
        ("Lambdas and Higher-Order Functions", "Pass functions as arguments and return functions from other functions."),
        ("Partial Application", "Bind some arguments now and provide the rest at a later call."),
    )),
    ("Decorators", (
        ("Wrapping Functions", "Use a decorator to add behavior while keeping the original function callable."),
        ("Decorator Arguments and Classes", "Compare decorators configured with arguments and decorators applied to classes."),
    )),
    ("Class Design", (
        ("Attribute Access and Properties", "Choose where to validate or compute an attribute."),
        ("Dataclasses and Protocols", "Compare generated data containers with interfaces defined by behavior."),
    )),
)

ICS32 = (
    ("Files, Paths, and Exceptions", (
        ("File Systems and Paths", "Use pathlib to work with paths, directories, and files."),
        ("File I/O and Error Handling", "Read text files and handle expected failures."),
    )),
    ("Modules, Testing, and Recursion", (
        ("Modules and Libraries", "Split a program into importable modules."),
        ("Testing and Recursive Functions", "Test base cases and smaller recursive subproblems."),
    )),
    ("Networks and Protocols", (
        ("TCP Sockets", "Describe how client and server programs exchange data."),
        ("Messages and Protocols", "Identify where messages start and end in a data stream."),
    )),
    ("Classes and Interfaces", (
        ("Objects and Methods", "Group state and behavior in a class."),
        ("Duck Typing", "Define what a component must do so different implementations can work together."),
    )),
    ("HTTP and Web APIs", (
        ("URLs, Requests, and Responses", "Identify URL parts and interpret an HTTP response."),
        ("JSON and API Errors", "Read structured results and handle unsuccessful responses."),
    )),
    ("Two-Dimensional Lists and Test-Driven Development", (
        ("Grids and Boundaries", "Use row and column indexes and check for out-of-bounds positions."),
        ("Test-Driven Development", "Start with a failing test and use it to guide a small implementation."),
    )),
    ("Third-Party Libraries and Pygame", (
        ("Using Third-Party Packages", "Install a package and use its documentation to find the functions you need."),
        ("Pygame Events and Sound", "Connect user input, rendering, and audio in a game loop."),
    )),
    ("GUI Programming with Tkinter", (
        ("Widgets and Layout", "Arrange controls in a window."),
        ("Event-Driven Applications", "Connect GUI events to callbacks and share application state."),
    )),
)

COURSES = {
    "33": ("Intermediate Programming", ICS33),
    "32": ("Programming with Software Libraries", ICS32),
}


class Command(BaseCommand):
    help = "Add the ICS 33 and ICS 32 lesson outlines while preserving existing content."

    def add_arguments(self, parser):
        parser.add_argument("--course", choices=COURSES, help="Import just one course by number.")

    @transaction.atomic
    def handle(self, *args, **options):
        for number in (options["course"],) if options["course"] else COURSES:
            course_name, outline = COURSES[number]
            try:
                course = Course.objects.select_for_update().get(course_code__iregex=rf"^ics\s*{number}$")
            except Course.DoesNotExist:
                course, _ = Course.objects.get_or_create(
                    course_code=f"ICS {number}", defaults={"course_name": course_name}
                )
            except Course.MultipleObjectsReturned as error:
                raise CommandError(f"Multiple courses match ICS {number}. Resolve them before importing.") from error

            for lesson_name, sections in outline:
                lesson = course.lessons.filter(lesson_name=lesson_name).order_by("pk").first()
                if lesson is None:
                    lesson = course.lessons.create(lesson_name=lesson_name)

                position = lesson.sections.aggregate(last=Max("position"))["last"] or 0
                titles = set(lesson.sections.values_list("title", flat=True))
                for title, text in sections:
                    if title not in titles:
                        position += 1
                        lesson.sections.create(title=title, text=text, position=position)

            self.stdout.write(self.style.SUCCESS(f"ICS {number} lesson outline is ready."))
