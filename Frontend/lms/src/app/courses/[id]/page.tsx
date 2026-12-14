import Link from "next/link";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { fetchCoursesApi, type Course } from "@/lib/courses-api";

type Props = { params: Promise<{ id: string }> };
type CourseDetail = Course & { lessons: { id: number; lesson_name: string }[] };

async function CourseContent({ params }: Props) {
  const { id } = await params;
  if (!/^[1-9][0-9]*$/.test(id)) notFound();

  const response = await fetchCoursesApi(id);
  if (response?.status === 404) notFound();
  if (!response?.ok) return <p>Could not load this course.</p>;

  const course: CourseDetail = await response.json();

  return (
    <>
      <h1>{course.course_code} — {course.course_name}</h1>
      <h2>Lessons</h2>
      {course.lessons.length === 0 ? (
        <p>No lessons have been added yet.</p>
      ) : (
        <ul>
          {course.lessons.map((lesson) => <li key={lesson.id}>{lesson.lesson_name}</li>)}
        </ul>
      )}
    </>
  );
}

export default function CoursePage({ params }: Props) {
  return (
    <section className="dashboard-card">
      <Link href="/courses">Back to courses</Link>
      <Suspense fallback={<p>Loading course…</p>}>
        <CourseContent params={params} />
      </Suspense>
    </section>
  );
}
