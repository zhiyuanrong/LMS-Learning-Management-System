export type Course = {
  id: number;
  course_code: string;
  course_name: string;
};

export type CourseDetail = Course & {
  lessons: {
    id: number;
    lesson_name: string;
    sections: { id: number; title: string; text: string }[];
  }[];
};

export function fetchCoursesApi(courseId?: string) {
  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const path = courseId ? `/api/courses/${encodeURIComponent(courseId)}/` : "/api/courses/";
  return fetch(new URL(path, baseUrl), { cache: "no-store" }).catch(() => null);
}
