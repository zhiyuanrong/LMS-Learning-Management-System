import Link from "next/link";
import { cookies } from "next/headers";
import { DashboardIcon } from "@/components/dashboard-icon";
import { fetchCoursesApi, type Course } from "@/lib/courses-api";

import { courseDescription, courseSchema, SITE_URL } from "@/lib/seo";
import { JsonLd } from "@/components/json-ld";

type Progress = { id: number; completed: number; total: number };

async function getCourseProgress() {
  const session = (await cookies()).get("sessionid");
  if (!session) return new Map<number, Progress>();

  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL("/api/me/course-progress/", baseUrl), {
    headers: { Cookie: `sessionid=${session.value}` },
    cache: "no-store",
  }).catch(() => null);

  if (!response?.ok) return new Map<number, Progress>();
  const { courses }: { courses: Progress[] } = await response.json();
  return new Map(courses.map((course) => [course.id, course]));
}

export async function CourseList() {
  const [response, progress] = await Promise.all([fetchCoursesApi(), getCourseProgress()]);

  if (!response?.ok) return <p>Could not load courses.</p>;

  const { courses }: { courses: Course[] } = await response.json();
  if (courses.length === 0) return <p>No courses have been added yet.</p>;

  return (
    <>
    <JsonLd data={{ "@context": "https://schema.org", "@type": "ItemList", itemListElement: courses.filter(courseDescription).map((course, index) => ({ "@type": "ListItem", position: index + 1, url: `${SITE_URL}/courses/${course.id}`, item: courseSchema(course) })) }} />
    <ul className="catalog-grid">
      {courses.map((course) => {
        const code = course.course_code.replace(/^ics\s*(\d+)$/i, "ICS $1");
        const description = courseDescription(course);
        const record = progress.get(course.id);
        const percent = record && record.total > 0
          ? Math.round((record.completed / record.total) * 100)
          : null;

        return (
          <li key={course.id} className="catalog-card">
            <Link href={`/courses/${course.id}`} className="catalog-course-link">
              <div className="catalog-course-body">
                <h3 className="catalog-course-heading">
                  {code}
                  <span>{course.course_name}</span>
                </h3>
                <div className="catalog-course-bottom">
                  {description && <p>{description}</p>}
                  <div className="catalog-footer">
                    {percent !== null && <span className="catalog-percent">{percent}% complete</span>}
                    <span className="catalog-action">
                      {record && record.completed > 0 ? "Continue" : "Open course"}
                      <DashboardIcon name="arrow" />
                    </span>
                  </div>
                </div>
              </div>
            </Link>
          </li>
        );
      })}
    </ul>
    </>
  );
}
