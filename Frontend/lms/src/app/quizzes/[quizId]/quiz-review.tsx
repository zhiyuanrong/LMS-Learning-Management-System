"use client";

import { useEffect, useRef } from "react";
import type { CSSProperties } from "react";
import type { QuizQuestion } from "./quiz-form";
import type { LatestAttempt, QuestionResult } from "./quiz-result-types";
import { highlightedLine } from "@/components/python-highlight";
import styles from "./quiz.module.css";

const statusText = { correct: "Correct", incorrect: "Incorrect", unanswered: "Unanswered" };

export function QuizReview({ questions, result, onRetake }: { questions: QuizQuestion[]; result: LatestAttempt; onRetake: () => void }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);
  // Preserve the full layout for legacy attempts without inventing missing answers.
  const details = "question_results" in result && Array.isArray(result.question_results) ? result : null;
  const byId = new Map(details?.question_results.map((item) => [item.id, item]) ?? []);
  const reviewed = questions.map((question, index) => ({ question, index, item: byId.get(question.id) }));
  const missingDetails = reviewed.filter(({ item }) => !item);
  const reviewLinks = details ? reviewed.filter(({ item }) => !item || item.status !== "correct") : reviewed;
  const hasScore = typeof result.correct === "number" && typeof result.total === "number";
  const percent = typeof result.correct === "number" && typeof result.total === "number" && result.total > 0 ? Math.round(result.correct / result.total * 100) : null;
  const wrong = details ? details.total - details.correct - details.unanswered : null;

  return (
    <section className={styles.review} aria-label="Quiz results">
      <aside className={styles.reviewSidebar} aria-label="Quiz summary">
        <div className={styles.reviewBox}>
          <h2 ref={heading} tabIndex={-1}>Quiz score</h2>
          <div
            className={styles.scoreRing}
            style={{ "--score": `${percent ?? 0}%` } as CSSProperties}
            role="img"
            aria-label={percent === null ? "Previous quiz score unavailable" : `${percent} percent, ${result.correct} of ${result.total} correct`}
          >
            <div className={styles.scoreCenter}><strong>{percent === null ? "—" : `${percent}%`}</strong><span>{hasScore ? `${result.correct} / ${result.total}` : "Completed"}</span></div>
          </div>
          <dl className={styles.scoreBreakdown}>
            <div><dt><span className={styles.correctDot} />Correct</dt><dd>{result.correct ?? "—"}</dd></div>
            <div><dt><span className={styles.wrongDot} />Incorrect</dt><dd>{wrong ?? "—"}</dd></div>
            <div><dt><span className={styles.blankDot} />Unanswered</dt><dd>{details?.unanswered ?? "—"}</dd></div>
          </dl>
          <div className={styles.subscores}>
            <ScoreRow label="Multiple choice" correct={details ? details.mc_correct ?? (missingDetails.length === 0 ? reviewed.filter(({ question, item }) => question.kind === "mc" && item?.status === "correct").length : null) : null} total={details?.mc_total ?? questions.filter((q) => q.kind === "mc").length} />
            {questions.some((q) => q.kind === "coding") && <ScoreRow label="Coding" correct={details ? details.coding_correct ?? (missingDetails.length === 0 ? reviewed.filter(({ question, item }) => question.kind === "coding" && item?.status === "correct").length : null) : null} total={details?.coding_total ?? questions.filter((q) => q.kind === "coding").length} />}
          </div>
          {!details && <p className={styles.hint}>Only the overall score was saved for this earlier attempt. A new attempt will include detailed results.</p>}
          <RetakeButton onRetake={onRetake} />
        </div>
        <div className={styles.reviewBox}>
          <h2>{details ? "Questions to review" : "Questions"} <span className={styles.missedCount}>{reviewLinks.length}</span></h2>
          {reviewLinks.length === 0 ? <p className={styles.hint}>{missingDetails.length ? "Detailed answers are unavailable." : "You answered every question correctly."}</p> :
            <ul className={styles.missedList}>
              {reviewLinks.map(({ question, index, item }) => (
                <li key={question.id}>
                  <a href={`#review-question-${question.id}`}>
                    <span className={styles.missedTitle}>Question {index + 1}<span className={!item ? styles.unknownStatus : undefined}>{item ? statusText[item.status] : "Not recorded"}</span></span>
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
          <article id={`review-question-${question.id}`} key={question.id} className={`${styles.reviewQuestion} ${!item ? styles.questionUnknown : item.status === "correct" ? styles.questionCorrect : styles.questionMissed}`}>
            <header className={styles.questionHeader}>
              <h3>Question {index + 1}</h3>
              <span className={styles.questionStatus}>{item ? `${item.status === "correct" ? "✓" : item.status === "incorrect" ? "×" : "–"} ${statusText[item.status]}` : "Answer not recorded"}</span>
              <span className={styles.pointLabel}>{item ? item.status === "correct" ? 1 : 0 : "—"} / 1</span>
            </header>
            <p className={styles.reviewPrompt}>{question.prompt}</p>
            {question.kind === "coding" ? <CodingReview item={item} solution={result.sample_solutions?.[String(question.id)]} explanation={result.sample_solution_explanations?.[String(question.id)]} /> : <ChoiceReview question={question} item={item} />}
          </article>
        ))}
        {details && missingDetails.length > 0 && <p role="alert">Some review details are unavailable. You can retake the quiz to get a fresh result.</p>}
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

function ScoreRow({ label, correct, total }: { label: string; correct: number | null; total: number }) {
  return <div className={styles.scoreRow}>
    <div><span>{label}</span><strong>{correct ?? "—"} / {total}</strong></div>
    <div className={styles.subscoreTrack}>{correct !== null && <span style={{ width: `${total ? correct / total * 100 : 0}%` }} />}</div>
  </div>;
}

function ChoiceReview({ question, item }: { question: QuizQuestion; item?: QuestionResult }) {
  const correctIds = item?.correct_choice_ids ?? [];
  return <>
    <ol className={styles.reviewChoices}>
      {question.choices.map((choice, index) => {
        const isCorrect = correctIds.includes(choice.id);
        const selected = item?.selected_choice_id === choice.id;
        const className = isCorrect ? styles.choiceCorrect : selected ? styles.choiceWrong : "";
        return <li key={choice.id} className={`${styles.reviewChoice} ${className}`}>
          <span className={styles.choiceLetter}>{String.fromCharCode(65 + index)}</span>
          <span className={styles.choiceText}>{choice.prompt}</span>
          {(isCorrect || selected) && <span className={styles.choiceLabel}>{isCorrect ? selected ? "✓ Your answer · Correct" : "✓ Correct answer" : "× Your answer"}</span>}
        </li>;
      })}
    </ol>
    <div className={styles.explanation}>
      <h4>{item ? "Explanation" : "Previous answer"}</h4>
      <p>{!item ? "Your previous answer and feedback are unavailable." : item.explanation || (correctIds.length ? `Correct answer: ${question.choices.filter((choice) => correctIds.includes(choice.id)).map((choice) => choice.prompt).join(", ")}. An explanation has not been added for this question yet.` : "An answer key has not been added for this question.")}</p>
    </div>
  </>;
}

function CodingReview({ item, solution, explanation }: { item?: QuestionResult; solution?: string; explanation?: string }) {
  return <>
    {item?.submitted_code != null && <div className={styles.submittedCode}>
      <div className={styles.codeTitle}>Your Python code</div>
      <pre><code>{item.submitted_code.split("\n").map((line, index) => (
        <span key={index} className={styles.codeLine}><span aria-hidden="true" className={styles.codeNumber}>{index + 1}</span><span>{highlightedLine(line) || " "}</span></span>
      ))}</code></pre>
    </div>}
    <div className={styles.explanation}>
      <h4>Grading feedback</h4>
      <p>{!item ? "Your previous code and feedback are unavailable." : item.status === "correct" ? "Your code passed the grading checks." : item.status === "unanswered" ? "You did not submit code for this question." : "Your code did not pass the grading checks. Review the required behavior and consider edge cases, exceptions and return values."}</p>
    </div>
    {solution && <details className={styles.sampleSolution}>
      <summary>Example answer</summary>
      <p className={styles.hint}>One possible solution. Other implementations can also pass the grading checks.</p>
      <div className={styles.submittedCode}>
        <div className={styles.codeTitle}>Python</div>
        <pre tabIndex={0}><code>{solution.split("\n").map((line, index) => (
          <span key={index} className={styles.codeLine}><span aria-hidden="true" className={styles.codeNumber}>{index + 1}</span><span>{highlightedLine(line) || " "}</span></span>
        ))}</code></pre>
      </div>
      {explanation && <div className={styles.explanation}>
        <h4>How it works</h4>
        <p>{explanation}</p>
      </div>}
    </details>}
  </>;
}
