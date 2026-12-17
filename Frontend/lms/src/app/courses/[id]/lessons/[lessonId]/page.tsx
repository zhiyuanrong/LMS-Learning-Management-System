import Link from "next/link";
import { cookies } from "next/headers";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { fetchCoursesApi, type CourseDetail } from "@/lib/courses-api";
import styles from "../../course-detail.module.css";

type Props = { params: Promise<{ id: string; lessonId: string }> };

type LessonProgress = { percent: number; completed_section_ids: number[] };

async function getProgress(id: string): Promise<LessonProgress | null> {
  const session = (await cookies()).get("sessionid");
  if (!session) return null;
  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL(`/api/lessons/${id}/progress/`, base), {
    headers: { Cookie: `sessionid=${session.value}` },
    cache: "no-store",
  }).catch(() => null);
  return response?.ok ? response.json() : null;
}

async function LessonContent({ params }: Props) {
  const { id, lessonId } = await params;
  if (!/^[1-9][0-9]*$/.test(id) || !/^[1-9][0-9]*$/.test(lessonId)) notFound();

  const [response, progress] = await Promise.all([fetchCoursesApi(id), getProgress(lessonId)]);
  if (response?.status === 404) notFound();
  if (!response?.ok) return <p>Could not load this lesson.</p>;

  const course: CourseDetail = await response.json();
  const lesson = course.lessons.find((item) => String(item.id) === lessonId);
  if (!lesson) notFound();

  const code = course.course_code.replace(/^ics\s*(\d+)$/i, "ICS $1");

  return (
    <article className={styles.reader}>
      <Link href={`/courses/${course.id}`}>← {code} lessons</Link>
      <header className={styles.readerHeading}>
        <h1>{lesson.lesson_name}</h1>
        {progress && <p>{progress.percent}% complete</p>}
      </header>
      {lesson.sections.length === 0 ? <p>No content has been added to this lesson yet.</p> : (
        lesson.sections.map((section, index) => (
          <section key={section.id} id={`section-${section.id}`} className={styles.readerSection}>
            <h2>{index + 1} {section.title}</h2>
            {progress?.completed_section_ids.includes(section.id) && (
              <p className={styles.readerSectionStatus}>Completed</p>
            )}
            <p className={styles.sectionText}>{section.text || "This section has no content yet."}</p>
          </section>
        ))
      )}
    </article>
  );
}

export default function LessonPage({ params }: Props) {
  return (
    <Suspense fallback={<p className={styles.loading}>Loading lesson…</p>}>
      <LessonContent params={params} />
    </Suspense>
  );
}
