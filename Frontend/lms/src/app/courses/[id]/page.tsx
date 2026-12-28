import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { fetchCoursesApi, type CourseOutline } from "@/lib/courses-api";
import styles from "./course-detail.module.css";
import { CourseQuizzes, type CourseQuiz } from "./course-quizzes";

import { courseTitle, courseDescription, courseSchema, pageMetadata } from "@/lib/seo";
import { JsonLd } from "@/components/json-ld";

type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props) {
  const { id } = await params;
  if (!/^[1-9][0-9]*$/.test(id)) notFound();
  const response = await fetchCoursesApi(id);
  if (response?.status === 404) notFound();
  if (!response?.ok) return { title: "Course" };
  const course: CourseOutline = await response.json();
  return pageMetadata(courseTitle(course), courseDescription(course) ?? `Study ${courseTitle(course)} on 999 HUB.`, `/courses/${id}`);
}

async function CourseContent({ params }: Props) {
  const { id } = await params;
  if (!/^[1-9][0-9]*$/.test(id)) notFound();

  const response = await fetchCoursesApi(id);
  if (response?.status === 404) notFound();
  if (!response?.ok) return <p>Could not load this course.</p>;

  const course: CourseOutline & { quizzes?: CourseQuiz[] } = await response.json();
  const code = course.course_code.replace(/^ics\s*(\d+)$/i, "ICS $1");
  const lessonCount = course.lessons.length;

  return (
    <div className={styles.layout}>
      <JsonLd data={{ "@context": "https://schema.org", ...courseSchema(course) }} />
      <header className={styles.coursePanel}>
        <Link href="/courses">← Courses</Link>
        <h1>{code}<span>{course.course_name}</span></h1>
        <p>{lessonCount} {lessonCount === 1 ? "lesson" : "lessons"}</p>
      </header>
      <section className={styles.content} aria-labelledby="lessons-heading">
        <h2 id="lessons-heading">Lessons</h2>
        {course.lessons.length === 0 ? (
          <p>No lessons have been added yet.</p>
        ) : (
          <ul className={styles.lessons}>
            {course.lessons.map((lesson, index) => (
              <li key={lesson.id} className={styles.lessonRow}
                style={{ animationDelay: `${Math.min(index, 12) * 80}ms` }}>
                <Link className={styles.lesson} href={`/courses/${course.id}/lessons/${lesson.id}`}>
                  {lesson.lesson_name}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
      <CourseQuizzes quizzes={course.quizzes} lessonCount={lessonCount} />
    </div>
  );
}

export default function CoursePage({ params }: Props) {
  return (
    <Suspense fallback={<p className={styles.loading}>Loading course…</p>}>
      <CourseContent params={params} />
    </Suspense>
  );
}
