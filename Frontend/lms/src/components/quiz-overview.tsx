import Link from "next/link";
import { DashboardIcon } from "./dashboard-icon";
import { Card, CardHeader, CardTitle } from "@/components/dashboard-card"
import { cookies } from "next/headers";

type QuizOverviewRow = {
  id: number;
  title: string;
  lesson__course__course_code: string;
  question_count: number;
  completed: boolean;
  score_correct: number | null;
  score_total: number | null;
  graded_at: string | null;
  completed_at: string | null;
};

export async function QuizOverview({ showAll = false }: { showAll?: boolean }) {
  const session = (await cookies()).get("sessionid");
  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";

  const response = await fetch(new URL("/api/quizzes/overview/", baseUrl), {
    cache: "no-store",
    headers: session ? { Cookie: `sessionid=${session.value}` } : undefined,
  }).catch(() => null);

  if (!response?.ok) return <p>Could not load quizzes.</p>;

  const { quizzes }: { quizzes: QuizOverviewRow[] } = await response.json();

  // The dashboard favors recently graded quizzes; the full list retains course order.
  const recentFirst = [...quizzes].sort((a, b) => {
    const aDate = a.graded_at ?? a.completed_at;
    const bDate = b.graded_at ?? b.completed_at;
    return (bDate ? Date.parse(bDate) : 0) - (aDate ? Date.parse(aDate) : 0);
  });
  const visible = showAll ? quizzes : recentFirst.slice(0, 3);

  return (
    <section className="quiz-overview" aria-labelledby="quiz-overview-title">
      <div className="quiz-heading">
        <h2 id="quiz-overview-title" className="subheading">{showAll ? "Quizzes" : "Quiz Overview"}</h2>
        {!showAll && <Link className="quiz-view-all" href="/quizzes">View all <DashboardIcon name="arrow" /></Link>}
      </div>

      {quizzes.length === 0 ? (
        <p>No quizzes have been added yet.</p>
      ) : (
        <div className="quiz-grid">
          {visible.map((quiz) => {
            const hasScore = typeof quiz.score_correct === "number" && typeof quiz.score_total === "number" && quiz.score_total > 0;
            const accuracy = hasScore ? Math.round(100 * quiz.score_correct! / quiz.score_total!) : null;
            return (
            <Card key={quiz.id}>
              <CardHeader>
                <CardTitle><Link href={`/quizzes/${quiz.id}`} className="quiz-card-title-link">{quiz.title}</Link></CardTitle>
                <DashboardIcon name="clipboard" />
              </CardHeader>
              <div className="quiz-content">
                <p className="muted-small">{quiz.lesson__course__course_code.replace(/^ics\s*(\d+)$/i, "ICS $1")}</p>
                <div className="quiz-row">
                  <span className={`quiz-status ${quiz.completed ? "default" : "secondary"}`}>{quiz.completed ? "Completed" : "Not started"}</span>
                  <span className="muted">
                    {quiz.question_count} {quiz.question_count === 1 ? "question" : "questions"}
                  </span>
                </div>
                <div className="quiz-track" aria-hidden="true">
                  {accuracy !== null && <div className="quiz-fill" style={{ width: `${accuracy}%` }} />}
                </div>
                <div className="quiz-summary">
                  <span className="medium">Score {hasScore ? `${quiz.score_correct} / ${quiz.score_total}` : "—"}</span>
                  <span className="muted">Accuracy {accuracy !== null ? `${accuracy}%` : "—"}</span>
                </div>
                {quiz.completed && !hasScore && <p className="muted-small">Score not recorded. Retake to update.</p>}
              </div>
            </Card>
          ); })}
        </div>
      )}
    </section>
  );
}
