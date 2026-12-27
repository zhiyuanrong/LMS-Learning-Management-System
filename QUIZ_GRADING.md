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

Start Docker Desktop and run these commands from the repository root.

### 1. Build the image and create local configuration (once)

```sh
sh Grader/dev.sh setup
sh Grader/dev.sh image
```

`Grader/Dockerfile` builds the local `lms-python-grader:local` image from
Python 3.13 slim. The image contains no LMS source, private tests, or credentials.
The setup command also generates a random development token in the git-ignored
`Grader/.env.local` file with owner-only permissions.

### 2. Start the worker (terminal 1)

```sh
sh Grader/dev.sh worker
```

The worker is a host process that calls Docker. It is not the container itself.
The worker accepts authenticated requests only on 127.0.0.1:8765. It creates a
fresh isolated container from the image for each coding job and removes it afterward.

### 3. Start Django (terminal 2)

```sh
sh Grader/dev.sh backend
```

The script loads the same token and configures Django's grading client. No changes
to the database or frontend and no re-seed are required. Keep running the existing
Next.js development server separately. If Django is already running, stop it
normally before starting it with this command.

### 4. Confirm the entire grading path (terminal 3)

```sh
sh Grader/dev.sh test
sh Grader/dev.sh smoke --quick
sh Grader/dev.sh smoke
sh Grader/dev.sh containers
```

Quick smoke tests cover correct/incorrect answers, timeout, Python error,
excess output and loopback-only network interfaces. The full smoke test additionally
runs all coding question reference solutions. Both use the actual Django grading
client over HTTP to contact the worker. After successful cleanup there should be
no leftover grading containers. For direct testing without starting HTTP use
`sh Grader/dev.sh smoke-direct --quick`. Finally submit a quiz in the browser to
verify that grading results and quiz progress are saved correctly.

The Docker worker creates a fresh unprivileged container with no network,
no host mounts, disabled logging, a read-only root filesystem, a bounded temporary
filesystem, CPU/memory/process limits, a five-second execution deadline and bounded
output. It removes the container after each attempt. A missing worker fails closed;
Judge0 remains supported when LMS_DOCKER_GRADER_URL is unset. The smoke tests run
only trusted examples and reference solutions. Passing smoke tests verifies
compatibility, not security.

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
