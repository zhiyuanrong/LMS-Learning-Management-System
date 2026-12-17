import { DashboardIcon } from "./dashboard-icon";
import Link from "next/link";
import { cookies } from "next/headers";
import { Card, CardHeader, CardTitle } from "@/components/dashboard-card";

type RecentLesson = {
  id: number;
  name: string;
  course_id: number;
  course_code: string;
  completed_at: string;
};

export async function RecentLessons() {
  const session = (await cookies()).get("sessionid");
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = session ? await fetch(new URL("/api/dashboard/recent-lessons/", base), {
    headers: { Cookie: `sessionid=${session.value}` },
    cache: "no-store",
  }).catch(() => null) : null;
  const data: { lessons: RecentLesson[] } | null = response?.ok ? await response.json() : null;

  return (
    <Card className="recent-sections-card">
      <CardHeader>
        <CardTitle>Recently Completed Lessons</CardTitle>
        <DashboardIcon name="book" />
      </CardHeader>
      {data?.lessons.length ? (
        <ul className="section-list">
          {data.lessons.map((lesson) => (
            <li key={lesson.id}>
              <Link className="recent-section-link quiz-content" href={`/courses/${lesson.course_id}/lessons/${lesson.id}`}>
                <p className="section-title">{lesson.name}</p>
                <p className="section-detail">
                  {lesson.course_code.replace(/^ics\s*(\d+)$/i, "ICS $1")} ·{" "}
                  <time dateTime={lesson.completed_at}>
                    {new Date(lesson.completed_at).toLocaleDateString("en-US", { month: "short", day: "numeric" })}
                  </time>
                </p>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="muted-small">
          {!session ? "Sign in to see completed lessons." : data ? "No lessons completed yet." : "Could not load completed lessons."}
        </p>
      )}
    </Card>
  );
}
