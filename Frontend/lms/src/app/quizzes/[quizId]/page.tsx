import { privateMetadata } from "@/lib/seo";
import Link from "next/link";
import { cookies } from "next/headers";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { QuizForm, type QuizQuestion } from "./quiz-form";
import type { GradingJob, LatestAttempt } from "./quiz-result-types";
import styles from "./quiz.module.css";

export const metadata = { ...privateMetadata, title: "Quiz" };

type Props = { params: Promise<{ quizId: string }> };

async function QuizContent({ params }: Props) {
  const { quizId } = await params;
  if (!/^[1-9][0-9]*$/.test(quizId)) notFound();
  const session = (await cookies()).get("sessionid");
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL(`/api/quizzes/${quizId}/`, base), {
    cache: "no-store",
    headers: session ? { Cookie: `sessionid=${session.value}` } : undefined,
  }).catch(() => null);
  if (response?.status === 404) notFound();
  if (!response?.ok) return <p>Could not load this quiz.</p>;

  const quiz: { id: number; title: string; course_id: number; signed_in: boolean; questions: QuizQuestion[]; latest_attempt?: LatestAttempt | null; grading_job?: GradingJob | null } = await response.json();
  return (
    <article className={styles.page}>
      <Link href={`/courses/${quiz.course_id}`}>← Back to course</Link>
      <h1>{quiz.title}</h1>
      {quiz.questions.length === 0 || quiz.questions.some((question) => question.kind !== "coding" && question.choices.length === 0)
        ? <p>This quiz is not ready yet.</p>
        : quiz.signed_in
          ? <QuizForm key={quiz.id} quizId={quiz.id} questions={quiz.questions} latestAttempt={quiz.latest_attempt ?? null} gradingJob={quiz.grading_job ?? null} />
          : <p><Link href="/sign-in">Sign in</Link> to take this quiz.</p>}
    </article>
  );
}

export default function QuizPage({ params }: Props) {
  return <Suspense fallback={<p>Loading quiz…</p>}><QuizContent params={params} /></Suspense>;
}
