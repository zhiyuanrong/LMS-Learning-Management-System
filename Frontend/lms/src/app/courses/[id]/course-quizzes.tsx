import Link from "next/link";
import styles from "./course-detail.module.css";

export type CourseQuiz = { id: number; title: string };

export function CourseQuizzes({ quizzes, lessonCount }: { quizzes?: CourseQuiz[]; lessonCount: number }) {
  return (
    <section className={`${styles.content} ${styles.quizzes}`} aria-labelledby="course-quizzes-heading">
      <h2 id="course-quizzes-heading">Quizzes</h2>
      {!Array.isArray(quizzes) ? <p>Could not load quizzes.</p> : quizzes.length === 0 ? <p>No quizzes have been added yet.</p> : (
        <ul className={styles.lessons}>
          {quizzes.map((quiz, index) => (
            <li key={quiz.id} className={styles.lessonRow}
              style={{ animationDelay: `${Math.min(lessonCount + index, 12) * 80}ms` }}>
              <Link href={`/quizzes/${quiz.id}`} className={`${styles.lesson} ${styles.quizRow}`}>{quiz.title}</Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
