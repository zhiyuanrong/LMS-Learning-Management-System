export type Course = {
  id: number;
  course_code: string;
  course_name: string;
};

export type CourseOutline = Course & {
  lessons: { id: number; lesson_name: string }[];
};

export type LessonDetail = {
  course: Course;
  lesson: {
    id: number;
    lesson_name: string;
    sections: { id: number; title: string; text: string }[];
  };
  lesson_number: number;
  quiz_id: number | null;
};

// Public learning content only: never forward session cookies or cache user progress.
function fetchPublicCourse(path: string) {
  const baseUrl = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  return fetch(new URL(path, baseUrl), { next: { revalidate: 300 } }).catch(() => null);
}

export function fetchCoursesApi(courseId?: string) {
  return fetchPublicCourse(courseId
    ? `/api/courses/${encodeURIComponent(courseId)}/?outline=1`
    : "/api/courses/");
}

export function fetchLessonApi(courseId: string, lessonId: string) {
  return fetchPublicCourse(
    `/api/courses/${encodeURIComponent(courseId)}/lessons/${encodeURIComponent(lessonId)}/`
  );
}
