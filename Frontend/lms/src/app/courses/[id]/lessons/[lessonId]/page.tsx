import Link from "next/link";
import { cookies } from "next/headers";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { fetchLessonApi, type LessonDetail } from "@/lib/courses-api";
import styles from "../../course-detail.module.css";
import { SectionContent } from "./section-content";
import { ReadingActivity } from "./reading-activity";

import { courseTitle, pageMetadata } from "@/lib/seo";

const quickReviewTitle = "Quick Review: Common Traps";

type Props = { params: Promise<{ id: string; lessonId: string }> };

type LessonProgress = { percent: number; completed_section_ids: number[]; quiz_finished: boolean };

export async function generateMetadata({ params }: Props) {
  const { id, lessonId } = await params;
  if (!/^[1-9][0-9]*$/.test(id) || !/^[1-9][0-9]*$/.test(lessonId)) notFound();
  const response = await fetchLessonApi(id, lessonId);
  if (response?.status === 404) notFound();
  if (!response?.ok) return { title: "Lesson" };
  const { course, lesson }: LessonDetail = await response.json();
  return pageMetadata(`${lesson.lesson_name} - ${course.course_code}`, `Study ${lesson.lesson_name} in ${courseTitle(course)} on 999 HUB.`, `/courses/${id}/lessons/${lessonId}`);
}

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

  const [response, progress] = await Promise.all([fetchLessonApi(id, lessonId), getProgress(lessonId)]);
  if (response?.status === 404) notFound();
  if (!response?.ok) return <p>Could not load this lesson.</p>;

  const { course, lesson, lesson_number: lessonNumber, quiz_id: quizId }: LessonDetail = await response.json();
  const code = course.course_code.replace(/^ics\s*(\d+)$/i, "ICS $1");

  const isIcs31 = code === "ICS 31" || code === "ICS 32" || code === "ICS 33";
  const sections = lesson.sections.map((section) => {
    const [text, review] = isIcs31
      ? section.text.split(`\n\n## ${quickReviewTitle}\n\n`, 2)
      : [section.text];
    return { ...section, title: isIcs31 ? section.title.replace(/_+/g, " ") : section.title, text, review };
  });
  const review = sections.find((section) => section.review)?.review;

  return (
    <article className={styles.reader}>
      <Link href={`/courses/${course.id}`}>← {code} lessons</Link>
      <header className={styles.readerHeading}>
        <h1>{lesson.lesson_name}</h1>
        {progress && <p>{progress.percent}% complete</p>}
      </header>
      <div className={isIcs31 && sections.length > 0 ? styles.lessonWithOutline : undefined}>
        {isIcs31 && sections.length > 0 && (
          <details className={styles.sectionOutline}>
            <summary>On this page</summary>
            <nav aria-label="Sections in this lesson">
              <ol>
                {sections.map((section, index) => (
                  <li key={section.id}>
                    <a href={`#section-${section.id}`}>
                      <span>{lessonNumber}.{index + 1}</span>
                      {section.title}
                    </a>
                  </li>
                ))}
                {review && (
                  <li><a className={styles.reviewLink} href="#quick-review">{quickReviewTitle}</a></li>
                )}
              </ol>
            </nav>
          </details>
        )}
        <ReadingActivity key={lesson.id} lessonId={lesson.id} enabled={progress !== null && sections.length > 0} className={styles.lessonSections}>
          {sections.length === 0 ? <p>No content has been added to this lesson yet.</p> : (
            sections.map((section, index) => (
              <section key={section.id} id={`section-${section.id}`} className={styles.readerSection} tabIndex={-1}>
                <h2>{isIcs31 ? `${lessonNumber}.${index + 1}` : index + 1} {section.title}</h2>
                {progress?.completed_section_ids.includes(section.id) && (
                  <p className={styles.readerSectionStatus}>Completed</p>
                )}
                {isIcs31 && section.text ? (
                  <SectionContent text={section.text} />
                ) : (
                  <p className={styles.sectionText}>{section.text || "This section has no content yet."}</p>
                )}
              </section>
            ))
          )}
          {review && (
            <section id="quick-review" className={`${styles.readerSection} ${styles.quickReview}`} tabIndex={-1}>
              <h2>{quickReviewTitle}</h2>
              <SectionContent text={review} />
            </section>
          )}
        </ReadingActivity>
      </div>
      {quizId && (
        <footer className={styles.lessonQuizFooter}>
          <Link className={styles.lessonQuizButton} href={`/quizzes/${quizId}`}>
            {progress?.quiz_finished ? "View quiz results" : "Start quiz"} →
          </Link>
        </footer>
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
