"use client";

import { useActionState } from "react";
import { submitQuiz } from "./actions";
import styles from "./quiz.module.css";

export type QuizQuestion = { id: number; prompt: string; choices: { id: number; prompt: string }[] };

export function QuizForm({ quizId, questions }: { quizId: number; questions: QuizQuestion[] }) {
  const [result, action, pending] = useActionState(submitQuiz.bind(null, quizId), null);
  if (result && typeof result.correct === "number") {
    return <p role="status">Quiz finished. Score: {result.correct} / {result.total}.</p>;
  }

  return (
    <form action={action} className={styles.form}>
      {questions.map((question) => (
        <fieldset key={question.id}>
          <legend>{question.prompt}</legend>
          {question.choices.map((choice) => (
            <label key={choice.id}>
              <input type="radio" name={String(question.id)} value={choice.id} required />
              {choice.prompt}
            </label>
          ))}
        </fieldset>
      ))}
      {result?.error && <p role="alert">{result.error}</p>}
      <button type="submit" disabled={pending}>{pending ? "Submitting…" : "Submit quiz"}</button>
    </form>
  );
}
