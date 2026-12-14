import { cookies } from "next/headers";
import { Card } from "@/components/dashboard-card";
import { CourseProgress, type CourseProgressRow } from "@/components/course-progress";

export async function CourseProgressPanel() {
  const session = (await cookies()).get("sessionid");
  if (!session) return <CourseProgress />;

  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL("/api/me/course-progress/", baseUrl), {
    headers: { Cookie: `sessionid=${session.value}` },
    cache: "no-store",
  }).catch(() => null);

  if (response?.status === 401) return <CourseProgress />;
  if (!response?.ok) return <Card><p>Could not load course progress.</p></Card>;

  const { courses }: { courses: CourseProgressRow[] } = await response.json();
  return <CourseProgress courses={courses} />;
}
