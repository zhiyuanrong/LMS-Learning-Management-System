import type { Metadata } from "next";
import type { Course } from "./courses-api";

export const SITE_URL = "https://999hubuciics.com";
export const SITE_NAME = "999 HUB";
export const SITE_DESCRIPTION = "An independent study hub for UCI ICS 31, ICS 32, and ICS 33, with Python lessons, practice quizzes, coding exercises, and progress tracking.";
export const SOCIAL_IMAGE = "/brand/social-preview.png";

export function pageMetadata(title: string, description: string, path: string): Metadata {
  return {
    title,
    description,
    alternates: { canonical: path },
    openGraph: { title: `${title} | ${SITE_NAME}`, description, url: path, siteName: SITE_NAME, type: "website", images: [{ url: SOCIAL_IMAGE, width: 1200, height: 630, alt: SITE_NAME }] },
    twitter: { card: "summary_large_image", title: `${title} | ${SITE_NAME}`, description, images: [SOCIAL_IMAGE] },
  };
}

export const privateMetadata = { robots: { index: false, follow: true } } satisfies Metadata;

export function courseTitle(course: Course) {
  return `${course.course_code.replace(/^ics\s*(\d+)$/i, "ICS $1")} – ${course.course_name}`;
}

const courseDescriptions: Record<string, string> = {
  ICS31: "Learn Python fundamentals, from variables and loops to functions and collections.",
  ICS32: "Build Python programs that work with files, modules, and libraries.",
  ICS33: "Explore intermediate Python with iterators, generators, and program design.",
};

export function courseDescription(course: Course) {
  return courseDescriptions[course.course_code.replace(/\s/g, "").toUpperCase()];
}

export function courseSchema(course: Course) {
  return {
    "@type": "Course",
    name: courseTitle(course),
    description: courseDescription(course) ?? `Study ${courseTitle(course)} on 999 HUB.`,
    url: `${SITE_URL}/courses/${course.id}`,
    provider: { "@type": "Organization", name: SITE_NAME, sameAs: SITE_URL },
  };
}
