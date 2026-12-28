"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import type { GradingJob } from "./quiz-result-types";
import type { QuizQuestion } from "./quiz-form";
import { QuizReview } from "./quiz-review";
import styles from "./quiz.module.css";

export function GradingProgress({ quizId, initialJob, questions, onRetake, onRetry }: {
  quizId: number; initialJob: GradingJob; questions: QuizQuestion[];
  onRetake: () => void; onRetry: (answers: Record<number, string>) => void;
}) {
  const [job, setJob] = useState(initialJob);
  const [connection, setConnection] = useState("");
  const router = useRouter();
  const active = job.status === "queued" || job.status === "running";
  useEffect(() => {
    if (!active) return;
    let stopped = false;
    let timer: ReturnType<typeof setTimeout>;
    const controller = new AbortController();
    async function poll() {
      let wait = 3500;
      try {
        const response = await fetch(`/api/quizzes/${quizId}/jobs/${job.id}`, { cache: "no-store", signal: controller.signal });
        if (stopped) return;
        if (response.status === 401 || response.status === 404) {
          setConnection("Cannot access this submission. Sign in again, or reload the quiz.");
          return;
        }
        if (!response.ok) throw new Error("Status unavailable");
        const next: GradingJob = await response.json();
        if (stopped) return;
        setJob(next);
        setConnection("");
        if (next.status === "completed") {
          router.refresh();
          return;
        }
        if (next.status === "failed") return;
      } catch {
        if (stopped) return;
        setConnection("Reconnecting to the grading service… Your submission is saved.");
        wait = 8000;
      }
      if (!stopped) timer = setTimeout(poll, wait);
    }
    timer = setTimeout(poll, 1200);
    return () => { stopped = true; clearTimeout(timer); controller.abort(); };
  }, [active, job.id, quizId, router]);

  if (job.status === "completed") return <QuizReview questions={questions} result={job.result} onRetake={onRetake} />;
  if (job.status === "failed") return (
    <section className={styles.gradingPanel} role="alert">
      <h2>Grading temporarily unavailable</h2>
      <p>{job.error}</p>
      <button type="button" onClick={() => onRetry(job.answers)}>Retry with saved answers</button>
    </section>
  );
  return (
    <section className={styles.gradingPanel} aria-live="polite">
      <span className={styles.gradingSpinner} aria-hidden="true" />
      <h2>{job.status === "queued" ? "Waiting for grading" : "Grading your quiz"}</h2>
      <p>Your submission is saved. You can leave this page and return to see your result.</p>
      {connection && <p role="status">{connection}</p>}
      <Link href="/quizzes">Return to quizzes</Link>
    </section>
  );
}
