import { pageMetadata } from "@/lib/seo";

export const metadata = pageMetadata("Courses", "Browse Python courses and practice materials for UCI ICS 31, ICS 32, and ICS 33.", "/courses");
import { Suspense } from "react";
import { CourseList } from "@/components/course-list";

export default function CoursesPage() {
  return (
    <div className="course-catalog">
      <header className="catalog-intro">
        <h1>Courses</h1>
        <p>Browse ICS 31, ICS 32, and ICS 33 programming courses.</p>
      </header>
      <Suspense fallback={<div className="catalog-grid" role="status" aria-label="Loading courses">
        {[1, 2, 3].map((item) => <div className="catalog-card catalog-loading-card" key={item} aria-hidden="true" />)}
      </div>}>
        <CourseList />
      </Suspense>
    </div>
  );
}
