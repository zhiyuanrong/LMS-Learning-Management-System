"use client";

import { useActionState, useState } from "react";
import { submitQuiz } from "./actions";
import styles from "./quiz.module.css";
import { CodeEditor } from "./code-editor";
import { QuizReview } from "./quiz-review";

export type QuizQuestion = {
  id: number;
  prompt: string;
  kind: "mc" | "coding";
  starter_code: string;
  choices: { id: number; prompt: string }[];
};

export function QuizForm({ quizId, questions }: { quizId: number; questions: QuizQuestion[] }) {
  const [result, action, pending] = useActionState(submitQuiz.bind(null, quizId), null);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  if (result && "correct" in result && typeof result.correct === "number") {
    return <QuizReview questions={questions} result={result} />;
  }

  return (
    <form action={action} className={styles.form}>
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
