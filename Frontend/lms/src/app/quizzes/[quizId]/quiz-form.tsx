"use client";

import { useActionState, useEffect, useRef, useState } from "react";
import { submitQuiz } from "./actions";
import styles from "./quiz.module.css";
import { CodeEditor } from "./code-editor";
import type { GradingJob, LatestAttempt } from "./quiz-result-types";
import { QuizReview } from "./quiz-review";
import { GradingProgress } from "./grading-progress";

export type QuizQuestion = {
  id: number;
  prompt: string;
  kind: "mc" | "coding";
  starter_code: string;
  choices: { id: number; prompt: string }[];
};

export function QuizForm({ quizId, questions: initialQuestions, latestAttempt, gradingJob }: { quizId: number; questions: QuizQuestion[]; latestAttempt: LatestAttempt | null; gradingJob: GradingJob | null }) {
  const [questions, setQuestions] = useState(initialQuestions);
  const [attempt, setAttempt] = useState(0);
  const [draft, setDraft] = useState<Record<number, string>>({});

  function retake(restore: Record<number, string> = {}) {
    // Remove a question-review anchor so it cannot scroll the new form back down.
    if (window.location.hash) {
      window.history.replaceState(window.history.state, "", window.location.pathname + window.location.search);
    }
    // Shuffle in the event handler, not during rendering or hydration. IDs are unchanged.
    setQuestions(questions.map((question) => {
      const choices = [...question.choices];
      for (let i = choices.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [choices[i], choices[j]] = [choices[j], choices[i]];
      }
      return { ...question, choices };
    }));
    setDraft(restore);
    setAttempt((current) => current + 1);
  }

  if (attempt === 0 && gradingJob) {
    return <GradingProgress quizId={quizId} initialJob={gradingJob} questions={questions} onRetake={() => retake()} onRetry={retake} />;
  }

  if (attempt === 0 && latestAttempt) {
    return <QuizReview questions={questions} result={latestAttempt} onRetake={() => retake()} />;
  }

  // Remount the action state and all editors for every new attempt.
  return <QuizAttempt key={`${quizId}:${attempt}`} quizId={quizId} questions={questions}
    isRetake={attempt > 0} initialAnswers={draft} onRetake={() => retake()} onRetry={retake} />;
}

function QuizAttempt({ quizId, questions, isRetake, initialAnswers, onRetake, onRetry }: {
  quizId: number; questions: QuizQuestion[]; isRetake: boolean; initialAnswers: Record<number, string>; onRetake: () => void; onRetry: (answers: Record<number, string>) => void;
}) {
  const form = useRef<HTMLFormElement>(null);
  const requestId = useRef<HTMLInputElement>(null);
  const submissionKey = useRef<string | null>(null);
  const [result, action, pending] = useActionState(submitQuiz.bind(null, quizId), null);
  const [answers, setAnswers] = useState<Record<number, string>>(initialAnswers);
  useEffect(() => {
    if (!isRetake) return;
    form.current?.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [isRetake]);
  if (result && "grading_job" in result) {
    return <GradingProgress quizId={quizId} initialJob={result.grading_job} questions={questions} onRetake={onRetake} onRetry={onRetry} />;
  }
  if (result && "correct" in result && typeof result.correct === "number") {
    return <QuizReview questions={questions} result={result} onRetake={onRetake} />;
  }

  return (
    <form ref={form} tabIndex={-1} aria-label="Quiz questions" action={action} className={styles.form} onSubmit={() => {
      if (requestId.current) {
        submissionKey.current ??= crypto.randomUUID();
        requestId.current.value = submissionKey.current;
      }
    }}>
      <input type="hidden" name="requestId" ref={requestId} />
      <p className={styles.hint}>You can skip any question. Unanswered questions count as zero points.</p>
      {questions.map((question, index) => (
        <fieldset key={question.id} disabled={pending}>
          <legend>Question {index + 1}</legend>
          <p className={styles.prompt}>{question.prompt}</p>
          {question.kind === "coding" ? (
            <CodeEditor
              id={question.id}
              starter={question.starter_code ?? ""}
              value={answers[question.id] ?? question.starter_code ?? ""}
              onChange={(value) => setAnswers((current) => ({ ...current, [question.id]: value }))}
            />
          ) : question.choices.map((choice) => (
            <label key={choice.id}>
              <input
                type="radio" name={String(question.id)} value={choice.id}
                checked={answers[question.id] === String(choice.id)}
                onChange={() => setAnswers((current) => ({ ...current, [question.id]: String(choice.id) }))}
              />
              {choice.prompt}
            </label>
          ))}
        </fieldset>
      ))}
      {result && "error" in result && result.error && <p role="alert">{result.error}</p>}
      <button type="submit" disabled={pending}>{pending ? "Submitting…" : "Submit quiz"}</button>
    </form>
  );
}
