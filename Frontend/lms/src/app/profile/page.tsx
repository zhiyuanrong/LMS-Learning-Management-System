import Link from "next/link";
import { cookies } from "next/headers";
import { Suspense } from "react";
import { DashboardIcon } from "@/components/dashboard-icon";
import styles from "./profile.module.css";

export const metadata = { title: "Profile | 999 HUB" };

type Profile = {
  username: string;
  display_name: string;
  joined_at: string;
  completed_sections: number;
  study_days: number;
  courses: { id: number; course_code: string; course_name: string; total: number; completed: number }[];
  recent_sections: {
    section_id: number;
    section__title: string;
    section__lesson__course__course_code: string;
    completed_at: string;
    course_id: number;
    lesson_id: number;
  }[];
};

const shortDate = new Intl.DateTimeFormat("en-US", {
  dateStyle: "medium",
  timeZone: "America/Los_Angeles",
});

function courseCode(code: string) {
  return code.replace(/^ics\s*(\d+)$/i, "ICS $1");
}

function ProfileStatus({ children }: { children: string }) {
  return <p className={styles.status}>{children}</p>;
}

function ProfileStats({ completed, studyDays }: { completed?: number; studyDays?: number }) {
  return (
    <dl className={styles.stats}>
      <div><dt>Sections completed</dt><dd>{completed ?? "—"}</dd></div>
      <div><dt>Study days</dt><dd>{studyDays ?? "—"}</dd></div>
    </dl>
  );
}

function GuestProfile() {
  return (
    <>
      <section className={styles.identity} aria-label="Account">
        <span className={`${styles.avatar} ${styles.guestAvatar}`} aria-hidden="true">
          <DashboardIcon name="user" />
        </span>
        <div>
          <h2>Guest</h2>
          <p className={styles.meta}><Link href="/sign-in">Sign in</Link> to view your profile and study progress.</p>
        </div>
        <ProfileStats />
      </section>
      <div className={styles.grid}>
        <section className={styles.panel} aria-labelledby="guest-courses">
          <h2 id="guest-courses">Course progress</h2>
          <p className={styles.meta}>Your course progress will appear here.</p>
        </section>
        <section className={styles.panel} aria-labelledby="guest-recent">
          <h2 id="guest-recent">Recently completed</h2>
          <p className={styles.meta}>Your completed sections will appear here.</p>
        </section>
      </div>
    </>
  );
}

async function ProfileContent() {
  const session = (await cookies()).get("sessionid");
  if (!session) return <GuestProfile />;

  const base = process.env.DJANGO_API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(new URL("/api/me/profile/", base), {
    headers: { Cookie: `sessionid=${session.value}` },
    cache: "no-store",
  }).catch(() => null);

  if (response?.status === 401) return <GuestProfile />;
  if (!response?.ok) return <ProfileStatus>Could not load your profile. Try again in a moment.</ProfileStatus>;

  const profile: Profile = await response.json();
  const name = profile.display_name.trim() || profile.username;
  const initials = name.split(/\s+/).slice(0, 2).map((part) => Array.from(part)[0]?.toUpperCase()).join("");

  return (
    <>
      <section className={styles.identity} aria-label="Account">
        <span className={styles.avatar} aria-hidden="true">{initials}</span>
        <div>
          <h2>{name}</h2>
          <p className={styles.meta}>@{profile.username}</p>
          <p className={styles.meta}>Joined <time dateTime={profile.joined_at}>{shortDate.format(new Date(profile.joined_at))}</time></p>
        </div>
        <ProfileStats completed={profile.completed_sections} studyDays={profile.study_days} />
      </section>
      <div className={styles.grid}>
        <section className={styles.panel} aria-labelledby="profile-courses">
          <h2 id="profile-courses">Course progress</h2>
          {profile.courses.length === 0 ? <p className={styles.meta}>No courses are available yet.</p> : (
            <ul className={styles.list}>
              {profile.courses.map((course) => (
                <li className={styles.progressRow} key={course.id}>
                  <Link href={`/courses/${course.id}`} className={styles.courseLink}>
                    <strong>{courseCode(course.course_code)}</strong>
                    <span className={styles.meta}>{course.course_name}</span>
                  </Link>
                  <div className={styles.progress}>
                    {course.total > 0 ? (
                      <>
                        <progress aria-label={`${courseCode(course.course_code)} section progress`} value={course.completed} max={course.total} />
                        <span className={styles.meta}>{course.completed} / {course.total} sections</span>
                      </>
                    ) : <span className={styles.meta}>No sections yet</span>}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
        <section className={styles.panel} aria-labelledby="profile-recent">
          <h2 id="profile-recent">Recently completed</h2>
          {profile.recent_sections.length === 0 ? <p className={styles.meta}>No sections completed yet.</p> : (
            <ul className={styles.list}>
              {profile.recent_sections.map((section) => (
                <li key={section.section_id}>
                  <Link className={styles.activityLink}
                    href={`/courses/${section.course_id}/lessons/${section.lesson_id}#section-${section.section_id}`}>
                    <DashboardIcon name="book" />
                    <span>
                      <strong>{section.section__title}</strong>
                      <span className={styles.meta}>
                        {courseCode(section.section__lesson__course__course_code)} ·{" "}
                        <time dateTime={section.completed_at}>{shortDate.format(new Date(section.completed_at))}</time>
                      </span>
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </>
  );
}

export default function ProfilePage() {
  return (
    <div className={styles.page}>
      <h1>Profile</h1>
      <Suspense fallback={<ProfileStatus>Loading your profile…</ProfileStatus>}>
        <ProfileContent />
      </Suspense>
    </div>
  );
}
