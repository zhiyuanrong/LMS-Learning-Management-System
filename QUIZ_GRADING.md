# Lesson quizzes

The quiz bank contains 25 lesson-specific quizzes: ICS 31 (6), ICS 32 (8), and ICS 33 (11). Each has 8 multiple-choice questions and 3 Python coding questions.

## Apply and seed

From the repository root after applying the course-content and quiz patches:

```sh
cd Backend
source .venv/bin/activate
python manage.py migrate
python manage.py load_ics31
python manage.py load_ics32
python manage.py load_ics33
python manage.py seed_quizzes
python manage.py test learning.test_coding_quizzes
```

Seeding synchronizes questions by quiz and question position; manual custom questions at those positions are replaced and extra questions on those quizzes are removed. Existing quizzes, lesson IDs and completion records are retained. Back up the database before applying in production. Use the Django admin to review the answer keys and reference code.

## Automatic code grading

Configure a dedicated, access-controlled Judge0-compatible service running on an isolated worker environment. Do not install a code execution service on the LMS database or Django host. Use an updated sandbox, disabled network access, strict runtime/memory/process limits, authentication, and independent worker infrastructure. The LMS does not locally execute student code. The runner is not included or deployed by this patch.

Before starting Django, set:

```sh
export JUDGE0_URL="https://YOUR_PRIVATE_JUDGE0_HOST"
export JUDGE0_PYTHON_LANGUAGE_ID="71"
# Optional depending on service authentication:
export JUDGE0_AUTH_TOKEN="YOUR_TOKEN"
```

The language ID is installation-specific: verify it is Python 3 and supports the language features in the exercises (Python 3.10+ recommended), and configure synchronous wait requests. If using RapidAPI, set JUDGE0_RAPIDAPI_KEY and JUDGE0_RAPIDAPI_HOST instead as required. Do not commit credentials. Use a current, maintained Judge0 installation with network access disabled by default. API reference: https://ce.judge0.com/docs

The backend forwards code and the private test harness to the runner; no student identity or login information is forwarded. Tests execute in the worker with constrained runtime and memory. The quiz shows separate MC and coding scores. An unavailable runner fails closed and leaves the quiz unfinished. All three coding questions must be graded before completion is recorded; a wrong answer earns zero points, not a network error. Existing completion semantics mark a submitted graded quiz finished regardless of score.

The harness is for learning-oriented grading, not tamper-proof exam proctoring: a determined student could attempt to inspect or interfere with in-sandbox tests. Do not expose the runner directly to students. Configure a shared Django cache for concurrent-submission locks and a production gateway with rate limits/quotas before enabling public access. Run an integration smoke test with the actual runner, then verify one passing, one failing, one timeout and one network-disabled submission. The checked-in reference solutions and mock-based endpoint tests do not establish the security of a particular runner deployment.
