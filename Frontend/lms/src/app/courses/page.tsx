import { Suspense } from "react";
import { CourseList } from "@/components/course-list";

export default function CoursesPage() {
  return (
    <div className="course-catalog">
      <header className="catalog-intro">
        <h1>Courses</h1>
        <p>Browse ICS 31, ICS 32, and ICS 33 programming courses.</p>
      </header>
      <section className="catalog-panel" aria-labelledby="catalog-title">
        <h2 id="catalog-title">Course Catalog</h2>
        <Suspense fallback={<p>Loading courses…</p>}>
          <CourseList />
        </Suspense>
      </section>
    </div>
  );
}
