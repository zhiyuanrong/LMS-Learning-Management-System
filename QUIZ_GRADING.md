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

## Local Docker grading (alternative to Judge0)

For development on your Mac, start Docker Desktop and run `docker pull python:3.13-slim`.
From the project root, generate a development token once and copy it into both
terminals (never commit it):

```sh
python3 -c 'import secrets; print(secrets.token_hex(32))'
```

Terminal 1, from the project root:

```sh
export LMS_GRADER_TOKEN="PASTE_YOUR_GENERATED_TOKEN"
python3 Grader/server.py
```

Terminal 2, restart Django with the same exact token:

```sh
cd Backend
source .venv/bin/activate
export LMS_GRADER_TOKEN="PASTE_YOUR_GENERATED_TOKEN"
export LMS_DOCKER_GRADER_URL="http://127.0.0.1:8765"
python manage.py runserver
```

No database migration or re-seed is required. The frontend is unchanged. The
Docker worker receives only the program and private test harness, creates a
fresh unprivileged container with no network, no host mounts, disabled logging,
a read-only root filesystem, a bounded temporary filesystem, CPU/memory/process
limits, a five-second execution deadline and bounded output. It removes the
container after each attempt. A missing worker fails closed; the existing
Judge0 configuration remains supported when LMS_DOCKER_GRADER_URL is unset.

Run `python3 -m unittest discover -s Grader -p 'test_*.py'` from the repo root.
To test actual Docker execution after Docker Desktop starts:

```sh
python3 Grader/smoke.py
```

The smoke script runs trusted examples and all existing reference solutions. A
passing smoke test verifies compatibility, not security.

**Local development only:** Docker Desktop with runc is not our production
security boundary. Do not open this worker to the internet, submit untrusted
public code on the development Mac, bind the Docker socket into Django or
disable sandbox restrictions. The worker intentionally listens only on
127.0.0.1, handles one job at a time, and requires a shared secret.

For production, use a dedicated disposable Linux worker host, not the Django
or database host; install and verify gVisor and launch with
`LMS_GRADER_RUNTIME=runsc` (no fallback). A private authenticated encrypted
connection or tunnel to the loopback worker, deployment supervision, resource
quotas/rate limits, a patched and pinned image, container cleanup monitoring,
and security testing are still required. Restrict worker cloud permissions and
network access. Do not use this local prototype as a production public service.
The existing test harness shares a Python process with student code, so test
contents and the success marker can potentially be inspected or spoofed by
malicious submissions. This is learning-oriented grading, not secure exams.
