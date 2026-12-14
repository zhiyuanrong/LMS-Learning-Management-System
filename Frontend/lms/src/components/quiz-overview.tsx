import Link from "next/link";
import { DashboardIcon } from "./dashboard-icon";
import { Card, CardHeader, CardTitle } from "@/components/dashboard-card"
import { cookies } from "next/headers";

type QuizOverviewRow = {
  id: number;
  title: string;
  lesson__course__course_code: string;
  question_count: number;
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
          {(showAll ? quizzes : quizzes.slice(0, 3)).map((quiz) => (
            <Card key={quiz.id}>
              <CardHeader>
                <CardTitle>{quiz.title}</CardTitle>
                <DashboardIcon name="clipboard" />
              </CardHeader>
              <div className="quiz-content">
                <p className="muted-small">{quiz.lesson__course__course_code.replace(/^ics\s*(\d+)$/i, "ICS $1")}</p>
                <div className="quiz-row">
                  <span className="quiz-status secondary">Not started</span>
                  <span className="muted">
                    {quiz.question_count} {quiz.question_count === 1 ? "question" : "questions"}
                  </span>
                </div>
                <div className="quiz-track" aria-hidden="true" />
                <div className="quiz-summary">
                  <span className="medium">Score —</span>
                  <span className="muted">Accuracy —</span>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </section>
  );
}
