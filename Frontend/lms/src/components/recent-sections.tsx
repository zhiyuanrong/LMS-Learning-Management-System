import { DashboardIcon } from "./dashboard-icon";
import Link from "next/link";
import { cookies } from "next/headers";
import { Card, CardHeader, CardTitle } from "@/components/dashboard-card";

type RecentSection = {
  section_id: number;
  course_id: number;
  lesson_completed: number;
  lesson_total: number;
  section__title: string;
  section__lesson__course__course_code: string;
  completed_at?: string;
};

export async function RecentSections() {
  const session = (await cookies()).get("sessionid");

  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL("/api/dashboard/recent-sections/", baseUrl), {
    headers: session ? { Cookie: `sessionid=${session.value}` } : undefined,
    cache: "no-store",
  }).catch(() => null);

  const data: { mode: "preview" | "completed"; sections: RecentSection[] } | null =
    response?.ok ? await response.json() : null;
  const sections = data?.sections.slice(0, 3) ?? [];
  const isPreview = data?.mode === "preview";
  const message = !data
    ? "Could not load recent sections."
    : isPreview
      ? "No sections have been added to ICS 31 yet."
      : "No sections completed yet.";

  return (
    <Card className="recent-sections-card">
      <CardHeader>
        <CardTitle>Recent Sections</CardTitle>
        <DashboardIcon name="book" />
      </CardHeader>

      {sections.length === 0 ? (
        <p className="muted-small">{message}</p>
      ) : (
        <ul className="section-list">
          {sections.map((section) => {
            const { lesson_completed: completed, lesson_total: total } = section;
            const percent = total > 0 ? Math.round((completed / total) * 100) : 0;

            return (
              <li key={section.section_id}>
                <Link className="recent-section-link quiz-content" href={`/courses/${section.course_id}`}>
                  <p className="section-title">{section.section__title}</p>
                  <p className="section-detail">
                    {section.section__lesson__course__course_code.replace(/^ics\s*(\d+)$/i, "ICS $1")}
                    {section.completed_at && (
                      <> · <DashboardIcon name="clock" /> <time dateTime={section.completed_at}>
                        {new Date(section.completed_at).toLocaleDateString("en-US", {
                          month: "short",
                          day: "numeric",
                        })}
                      </time></>
                    )}
                  </p>
                  <div className="quiz-track" aria-hidden="true">
                    <div className="quiz-fill" style={{ width: `${percent}%` }} />
                  </div>
                  <div className="quiz-summary">
                    <span className="medium">Lesson progress</span>
                    <span className="muted">{completed} / {total} · {percent}%</span>
                  </div>
                </Link>
              </li>
            );
          })}
        </ul>
      )}
    </Card>
  );
}
