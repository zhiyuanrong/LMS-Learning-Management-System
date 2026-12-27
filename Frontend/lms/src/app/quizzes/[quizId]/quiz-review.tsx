"use client";

import { useEffect, useRef } from "react";
import type { CSSProperties } from "react";
import type { QuizQuestion } from "./quiz-form";
import type { QuizResult, QuestionResult } from "./quiz-result-types";
import { highlightedLine } from "@/components/python-highlight";
import styles from "./quiz.module.css";

const statusText = { correct: "Correct", incorrect: "Incorrect", unanswered: "Unanswered" };

export function QuizReview({ questions, result, onRetake }: { questions: QuizQuestion[]; result: QuizResult; onRetake: () => void }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);
  // Fast Refresh can retain a submission created by the previous quiz format.
  // Never interpret missing review details as a perfect score or a wrong answer.
  if (!Array.isArray(result.question_results)) {
    return (
      <section className={styles.reviewBox} aria-label="Previous quiz result">
        <h2 ref={heading} tabIndex={-1}>Quiz score: {result.correct} / {result.total}</h2>
        <p>This result was created before detailed quiz reviews were available. Retake the quiz to see the detailed question review.</p>
        <RetakeButton onRetake={onRetake} />
      </section>
    );
  }
  const byId = new Map(result.question_results.map((item) => [item.id, item]));
  const reviewed = questions.flatMap((question, index) => {
    const item = byId.get(question.id);
    return item ? [{ question, index, item }] : [];
  });
  const missed = reviewed.filter(({ item }) => item.status !== "correct");
  const percent = result.total ? Math.round(result.correct / result.total * 100) : 0;
  const wrong = result.total - result.correct - result.unanswered;

  return (
    <section className={styles.review} aria-label="Quiz results">
      <aside className={styles.reviewSidebar} aria-label="Quiz summary">
        <div className={styles.reviewBox}>
          <h2 ref={heading} tabIndex={-1}>Quiz score</h2>
          <div
            className={styles.scoreRing}
            style={{ "--score": `${percent}%` } as CSSProperties}
            role="img"
            aria-label={`${percent} percent, ${result.correct} of ${result.total} correct`}
          >
            <div className={styles.scoreCenter}><strong>{percent}%</strong><span>{result.correct} / {result.total}</span></div>
          </div>
          <dl className={styles.scoreBreakdown}>
            <div><dt><span className={styles.correctDot} />Correct</dt><dd>{result.correct}</dd></div>
            <div><dt><span className={styles.wrongDot} />Incorrect</dt><dd>{wrong}</dd></div>
            <div><dt><span className={styles.blankDot} />Unanswered</dt><dd>{result.unanswered}</dd></div>
          </dl>
          <div className={styles.subscores}>
            <ScoreRow label="Multiple choice" correct={result.mc_correct ?? reviewed.filter(({ question, item }) => question.kind === "mc" && item.status === "correct").length} total={result.mc_total ?? questions.filter((q) => q.kind === "mc").length} />
            {questions.some((q) => q.kind === "coding") && <ScoreRow label="Coding" correct={result.coding_correct ?? 0} total={result.coding_total ?? 0} />}
          </div>
          <RetakeButton onRetake={onRetake} />
        </div>
        <div className={styles.reviewBox}>
          <h2>Questions to review <span className={styles.missedCount}>{missed.length}</span></h2>
          {missed.length === 0 ? <p className={styles.hint}>You answered every question correctly.</p> :
            <ul className={styles.missedList}>
              {missed.map(({ question, index, item }) => (
                <li key={question.id}>
                  <a href={`#review-question-${question.id}`}>
                    <span className={styles.missedTitle}>Question {index + 1}<span>{statusText[item.status]}</span></span>
                    <span className={styles.missedPrompt}>{question.prompt}</span>
                  </a>
                </li>
              ))}
            </ul>}
        </div>
      </aside>
      <div className={styles.reviewQuestions}>
        <h2>Question review</h2>
        {reviewed.map(({ question, index, item }) => (
          <article id={`review-question-${question.id}`} key={question.id} className={`${styles.reviewQuestion} ${item.status === "correct" ? styles.questionCorrect : styles.questionMissed}`}>
            <header className={styles.questionHeader}>
              <h3>Question {index + 1}</h3>
              <span className={styles.questionStatus}>{item.status === "correct" ? "✓" : item.status === "incorrect" ? "×" : "–"} {statusText[item.status]}</span>
              <span className={styles.pointLabel}>{item.status === "correct" ? 1 : 0} / 1</span>
            </header>
            <p className={styles.reviewPrompt}>{question.prompt}</p>
            {question.kind === "coding" ? <CodingReview item={item} /> : <ChoiceReview question={question} item={item} />}
          </article>
        ))}
        {reviewed.length !== questions.length && <p role="alert">Some review details are unavailable. You can retake the quiz to get a fresh result.</p>}
        <div className={styles.reviewActions}>
          <RetakeButton onRetake={onRetake} />
        </div>
      </div>
    </section>
  );
}

function RetakeButton({ onRetake }: { onRetake: () => void }) {
  return <button type="button" className={styles.reviewRetake} onClick={onRetake}>Retake quiz</button>;
}

function ScoreRow({ label, correct, total }: { label: string; correct: number; total: number }) {
  return <div className={styles.scoreRow}>
    <div><span>{label}</span><strong>{correct} / {total}</strong></div>
    <div className={styles.subscoreTrack}><span style={{ width: `${total ? correct / total * 100 : 0}%` }} /></div>
  </div>;
}

function ChoiceReview({ question, item }: { question: QuizQuestion; item: QuestionResult }) {
  const correctIds = item.correct_choice_ids ?? [];
  return <>
    <ol className={styles.reviewChoices}>
      {question.choices.map((choice, index) => {
        const isCorrect = correctIds.includes(choice.id);
        const selected = item.selected_choice_id === choice.id;
        const className = isCorrect ? styles.choiceCorrect : selected ? styles.choiceWrong : "";
        return <li key={choice.id} className={`${styles.reviewChoice} ${className}`}>
          <span className={styles.choiceLetter}>{String.fromCharCode(65 + index)}</span>
          <span className={styles.choiceText}>{choice.prompt}</span>
          {(isCorrect || selected) && <span className={styles.choiceLabel}>{isCorrect ? selected ? "✓ Your answer · Correct" : "✓ Correct answer" : "× Your answer"}</span>}
        </li>;
      })}
    </ol>
    <div className={styles.explanation}>
      <h4>Explanation</h4>
      <p>{item.explanation || (correctIds.length ? `Correct answer: ${question.choices.filter((choice) => correctIds.includes(choice.id)).map((choice) => choice.prompt).join(", ")}. An explanation has not been added for this question yet.` : "An answer key has not been added for this question.")}</p>
    </div>
  </>;
}

function CodingReview({ item }: { item: QuestionResult }) {
  return <>
    {item.submitted_code != null && <div className={styles.submittedCode}>
      <div className={styles.codeTitle}>Your Python code</div>
      <pre><code>{item.submitted_code.split("\n").map((line, index) => (
        <span key={index} className={styles.codeLine}><span aria-hidden="true" className={styles.codeNumber}>{index + 1}</span><span>{highlightedLine(line) || " "}</span></span>
      ))}</code></pre>
    </div>}
    <div className={styles.explanation}>
      <h4>Grading feedback</h4>
      <p>{item.status === "correct" ? "Your code passed the grading checks." : item.status === "unanswered" ? "You did not submit code for this question." : "Your code did not pass the grading checks. Review the required behavior and consider edge cases, exceptions and return values."}</p>
    </div>
  </>;
}
