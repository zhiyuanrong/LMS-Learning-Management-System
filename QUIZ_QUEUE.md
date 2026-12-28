# Durable quiz grading (PostgreSQL)

Render's web process validates and snapshots submissions, then returns HTTP 202.
A separate Django management process on the same Render instance claims queued
jobs through PostgreSQL, grades coding questions sequentially through the
existing authenticated EC2 grader, then commits the review, score and study day
atomically. The browser polls a private, session-authenticated status endpoint.
Multiple-choice-only and unchanged-starter submissions remain immediate.

- One active submission per user (across quizzes); request UUID deduplicates retries.
- At most 100 active queued/running jobs. Admission uses a short PostgreSQL
  transaction advisory lock; no external request takes place under a DB lock.
- One globally running job, even if two Render deployments overlap.
- Claim uses SELECT FOR UPDATE SKIP LOCKED on PostgreSQL; the unique running
  constraint is the final cross-worker guard. The external grader is unchanged.
- Transient runner failure: up to three attempts with 5/15 second backoff.
  Scores never change on infrastructure failure; expired 10-minute leases permit
  recovery after a process crash. Old workers cannot commit a stale lease.
- Temporary job data is retained for seven days; latest completed review stays
  in QuizCompletion. The worker clears hidden tests as soon as a job terminates.
- Status results are private, user-scoped, and uncached; hidden tests are not
  returned. Failed submissions can restore their own answers.
- The queue is deliberately serial; it improves responsiveness/reliability,
  not EC2 execution throughput. Longer queues will still take time.

## Local development
Run migrations once (use the configured development database, not production
unless intentionally deploying after backup):
```sh
sh Grader/dev.sh manage migrate
sh Grader/dev.sh worker # existing Docker worker terminal
sh Grader/dev.sh backend # existing Django terminal
sh Grader/dev.sh queue # additional consumer terminal
```
Start Next.js as usual. SQLite is suitable for local smoke tests only; exercise
actual concurrent claims on an isolated PostgreSQL database before load testing.

## Render production
Back up PostgreSQL before deployment. Push code; then change Render's Start
Command (Backend root) to `bash start-with-quiz-queue.sh` and deploy. The startup
script migrates and supervises both processes. No new EC2 security rules,
secrets, or paid services are needed. The previous start command does NOT
consume queued work. Deploy backend before deploying the frontend or verify
both have the new versions together. On Render's free plan the service can
sleep, which also pauses the consumer; pending jobs survive in PostgreSQL and
resume when the instance wakes. Watch memory and DB connections with the
additional process. A paid always-on worker is an optional later improvement.

Verify `Quiz grading queue worker ready.` in Render logs. Test with two
separate accounts, submit coding quizzes simultaneously, reload one tab while
pending, and verify both results independently. Check infrastructure failure
handling in staging; do not shut down the live grader to test it.
