# Curriculum audit v3

Updates all 75 coding-question test sets, corrects selected prompts, shuffles
multiple-choice presentation order independently of stored choice IDs, and
repairs lesson examples and SQL rendering. The automated tests check the bank,
reference solutions, documented output, and known incomplete submissions.

## Deploy

Run Django's normal migration command in the **production backend environment**
with the existing PostgreSQL connection configuration. Migration 0013 updates
only targeted canonical lesson sections and seeded quiz questions in place. It
does not replace rows, scores, saved reviews, progress, or choice IDs. If these
specific canonical sections were manually edited in the database, their text
will be replaced by the corrected canonical course material.

New installations should use the existing course loader commands and
`seed_quizzes` as usual. Existing installations do not need to reseed.
Already queued jobs contain a snapshot of the earlier tests and may finish with
those tests. Future submissions use the revised bank. Historical quiz results
are not retroactively regraded.

The EC2 grader receives a complete program from Django; the worker image or
service does not need a separate update for these changes.

## Tests

From Backend using its virtual environment:
```sh
python manage.py test learning
python manage.py makemigrations --check --dry-run
```

The new GitHub Actions workflow validates the curriculum and frontend rendering.
Local test results do not certify production or establish equivalence of all
possible student solutions. Output tests and source-structure checks are
learning-oriented; the execution sandbox is not a tamper-proof exam proctor.
Interactive TCP and GUI demonstrations require a local socket/display environment.
