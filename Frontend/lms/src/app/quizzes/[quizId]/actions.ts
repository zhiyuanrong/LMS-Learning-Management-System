"use server";

import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import type { GradingJob, QuizResult } from "./quiz-result-types";

export async function submitQuiz(quizId: number, _previous: unknown, form: FormData): Promise<QuizResult | { error: string } | { grading_job: GradingJob }> {
  if (!Number.isSafeInteger(quizId) || quizId < 1) return { error: "Quiz not found." };
  const session = (await cookies()).get("sessionid");
  if (!session) return { error: "Sign in to submit this quiz." };

  const base = new URL(process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000");
  const sessionCookie = `sessionid=${session.value}`;
  const csrf = await fetch(new URL("/api/account/csrf/", base), {
    headers: { Cookie: sessionCookie },
    cache: "no-store",
  }).catch(() => null);
  const csrfCookie = csrf?.headers.getSetCookie().find((item) => item.startsWith("csrftoken="))?.split(";")[0];
  if (!csrf?.ok || !csrfCookie) return { error: "Could not start a secure submission." };
  const { token }: { token: string } = await csrf.json();

  const answers = Object.fromEntries([...form].filter(([name]) => /^\d+$/.test(name)));
  const response = await fetch(new URL(`/api/quizzes/${quizId}/`, base), {
    method: "POST",
    headers: {
      Cookie: `${sessionCookie}; ${csrfCookie}`,
      Origin: base.origin,
      "X-CSRFToken": token,
      "Content-Type": "application/json",
      ...(form.get("requestId") ? { "X-Quiz-Request-Id": String(form.get("requestId")) } : {}),
    },
    body: JSON.stringify(answers),
    cache: "no-store",
  }).catch(() => null);
  const result = await response?.json().catch(() => null);
  if (!response?.ok || !result) return { error: result?.error ?? "Could not submit your quiz." };
  if (result.grading_job) return { grading_job: result.grading_job as GradingJob };
  if (!Array.isArray(result.question_results)) return { error: "Quiz review is unavailable. Restart the backend with the latest version." };
  revalidatePath("/");
  revalidatePath("/quizzes");
  revalidatePath("/profile");
  revalidatePath("/courses");
  revalidatePath("/courses/[id]", "page");
  revalidatePath("/courses/[id]/lessons/[lessonId]", "page");
  return {
    correct: result.correct as number, total: result.total as number, unanswered: result.unanswered as number,
    mc_correct: result.mc_correct as number | undefined, mc_total: result.mc_total as number | undefined,
    coding_correct: result.coding_correct as number | undefined, coding_total: result.coding_total as number | undefined,
    question_results: result.question_results as QuizResult["question_results"],
    sample_solutions: result.sample_solutions as QuizResult["sample_solutions"],
    sample_solution_explanations: result.sample_solution_explanations as QuizResult["sample_solution_explanations"],
  };
}
