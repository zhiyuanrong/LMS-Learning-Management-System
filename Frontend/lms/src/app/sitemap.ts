import type { MetadataRoute } from "next";
import { cacheLife } from "next/cache";
import { fetchCoursesApi, type Course, type CourseOutline } from "@/lib/courses-api";
import { SITE_URL } from "@/lib/seo";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  "use cache";
  cacheLife("minutes");
  const entries: MetadataRoute.Sitemap = [{ url: SITE_URL }, { url: `${SITE_URL}/courses` }];
  const response = await fetchCoursesApi();
  if (!response?.ok) return entries;
  const { courses }: { courses: Course[] } = await response.json();
  const outlines = await Promise.all(courses.map(async (course) => {
    const result = await fetchCoursesApi(String(course.id));
    return result?.ok ? await result.json() as CourseOutline : null;
  }));
  courses.forEach((course, i) => {
    const path = `${SITE_URL}/courses/${course.id}`;
    entries.push({ url: path });
    for (const lesson of outlines[i]?.lessons ?? []) entries.push({ url: `${path}/lessons/${lesson.id}` });
  });
  return entries;
}
