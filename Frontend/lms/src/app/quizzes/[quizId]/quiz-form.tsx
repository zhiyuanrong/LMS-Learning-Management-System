"use client";

import { useActionState, useEffect, useRef, useState } from "react";
import { submitQuiz } from "./actions";
import styles from "./quiz.module.css";
import { CodeEditor } from "./code-editor";
import type { LatestAttempt } from "./quiz-result-types";
import { QuizReview } from "./quiz-review";

export type QuizQuestion = {
  id: number;
  prompt: string;
  kind: "mc" | "coding";
  starter_code: string;
  choices: { id: number; prompt: string }[];
};

export function QuizForm({ quizId, questions, latestAttempt }: { quizId: number; questions: QuizQuestion[]; latestAttempt: LatestAttempt | null }) {
  const [attempt, setAttempt] = useState(0);

  function retake() {
    // Remove a question-review anchor so it cannot scroll the new form back down.
    if (window.location.hash) {
      window.history.replaceState(window.history.state, "", window.location.pathname + window.location.search);
    }
    setAttempt((current) => current + 1);
  }

  if (attempt === 0 && latestAttempt) {
    if ("question_results" in latestAttempt) {
      return <QuizReview questions={questions} result={latestAttempt} onRetake={retake} />;
    }
    return (
      <section className={styles.reviewBox} aria-label="Previous quiz result">
        <h2>{latestAttempt.correct !== null && latestAttempt.total !== null
          ? `Quiz score: ${latestAttempt.correct} / ${latestAttempt.total}` : "Quiz completed"}</h2>
        <p>Detailed answers were not saved for this earlier attempt. Retake the quiz to get a full review.</p>
        <button type="button" className={styles.reviewRetake} onClick={retake}>Retake quiz</button>
      </section>
    );
  }

  // Remount the action state and all editors for every new attempt.
  return <QuizAttempt key={`${quizId}:${attempt}`} quizId={quizId} questions={questions}
    isRetake={attempt > 0} onRetake={retake} />;
}

function QuizAttempt({ quizId, questions, isRetake, onRetake }: {
  quizId: number; questions: QuizQuestion[]; isRetake: boolean; onRetake: () => void;
}) {
  const form = useRef<HTMLFormElement>(null);
  const [result, action, pending] = useActionState(submitQuiz.bind(null, quizId), null);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  useEffect(() => {
    if (!isRetake) return;
    form.current?.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [isRetake]);
  if (result && "correct" in result && typeof result.correct === "number") {
    return <QuizReview questions={questions} result={result} onRetake={onRetake} />;
  }

  return (
    <form ref={form} tabIndex={-1} aria-label="Quiz questions" action={action} className={styles.form}>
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
      <button type="submit" disabled={pending}>{pending ? "Grading…" : "Submit quiz"}</button>
    </form>
  );
}
