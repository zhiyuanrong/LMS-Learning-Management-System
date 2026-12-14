import Image from "next/image";
import Link from "next/link";
import { cookies } from "next/headers";
import { DashboardIcon } from "@/components/dashboard-icon";
import { fetchCoursesApi, type Course } from "@/lib/courses-api";

const courseCovers: Record<string, { photo: string; description: string }> = {
  ICS31: {
    photo: "photo-1498050108023-c5249f4df085",
    description: "Learn Python fundamentals, from variables and loops to functions and collections.",
  },
  ICS32: {
    photo: "photo-1597239450996-ea7c2c564412",
    description: "Build Python programs that work with files, modules, and libraries.",
  },
  ICS33: {
    photo: "photo-1672309046475-4cce2039f342",
    description: "Explore intermediate Python with iterators, generators, and program design.",
  },
};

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
    <ul className="catalog-grid">
      {courses.map((course) => {
        const code = course.course_code.replace(/^ics\s*(\d+)$/i, "ICS $1");
        const cover = courseCovers[code.replace(/\s/g, "").toUpperCase()];
        const record = progress.get(course.id);
        const percent = record && record.total > 0
          ? Math.round((record.completed / record.total) * 100)
          : null;

        return (
          <li key={course.id} className="catalog-card">
            <Link href={`/courses/${course.id}`} className="catalog-course-link">
              <div className="catalog-cover">
                <Image
                  src={`https://images.unsplash.com/${cover?.photo ?? courseCovers.ICS31.photo}?auto=format&fit=crop&w=960&q=80`}
                  alt=""
                  fill
                  unoptimized
                  sizes="(max-width: 640px) 100vw, (max-width: 1000px) 50vw, 33vw"
                />
              </div>
              <div className="catalog-course-body">
                <span className="catalog-code">{code}</span>
                <h3>{course.course_name}</h3>
                {cover && <p>{cover.description}</p>}
                <div className="catalog-footer">
                  {percent !== null && <span className="catalog-percent">{percent}% complete</span>}
                  <span className="catalog-action">
                    {record && record.completed > 0 ? "Continue" : "Open course"}
                    <DashboardIcon name="arrow" />
                  </span>
                </div>
              </div>
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
