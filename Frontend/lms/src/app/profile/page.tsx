import { privateMetadata } from "@/lib/seo";
import Link from "next/link";
import { cookies } from "next/headers";
import { Suspense } from "react";
import { DashboardIcon } from "@/components/dashboard-icon";
import { ProfileSettings } from "./profile-settings";
import { UserAvatar } from "@/components/user-avatar";
import styles from "./profile.module.css";

export const metadata = { ...privateMetadata, title: "Profile" };

type Profile = {
  user_id: number;
  avatar_version?: string | null;
  username: string;
  display_name: string;
  email: string;
  joined_at: string;
  completed_sections: number;
  study_days: number;
  courses: { id: number; course_code: string; course_name: string; total: number; completed: number; quizzes_taken?: number; course_average?: number | null }[];

};

const shortDate = new Intl.DateTimeFormat("en-US", {
  dateStyle: "medium",
  timeZone: "America/Los_Angeles",
});

function courseCode(code: string) {
  return code.replace(/^ics\s*(\d+)$/i, "ICS $1");
}

function maskEmail(email: string) {
  const separator = email.lastIndexOf("@");
  if (separator < 1) return "******";
  const local = Array.from(email.slice(0, separator));
  return `${local.length > 2 ? local[0] : ""}******${email.slice(separator)}`;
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
        <section className={styles.panel} aria-labelledby="guest-settings">
          <h2 id="guest-settings">Settings</h2>
          <p className={styles.meta}>Sign in to change your display name or email.</p>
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

  return (
    <>
      <section className={styles.identity} aria-label="Account">
        <UserAvatar name={name} version={profile.avatar_version} className={styles.avatar} />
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
                    <div className={styles.courseAverage}>
                      <span>Course average</span>
                      <strong>{course.course_average == null ? "—" : `${course.course_average.toFixed(1)}%`}</strong>
                    </div>
                    {course.total > 0 ? (
                      <>
                        <progress aria-label={`${courseCode(course.course_code)} section progress`} value={course.completed} max={course.total} />
                        <span className={styles.meta}>{course.completed} / {course.total} sections</span>
                      </>
                    ) : <span className={styles.meta}>No sections yet</span>}
                    {course.quizzes_taken !== undefined && (
                      <span className={styles.meta}>{course.quizzes_taken === 0 ? "No graded quizzes yet" : `${course.quizzes_taken} graded quiz${course.quizzes_taken === 1 ? "" : "zes"}`}</span>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
        <ProfileSettings key={profile.user_id} name={name} username={profile.username} maskedEmail={maskEmail(profile.email)} avatarVersion={profile.avatar_version} />
      </div>
    </>
  );
}

async function EmailChangeNotice({ searchParams }: { searchParams: Promise<{ "email-changed"?: string }> }) {
  const params = await searchParams;
  return params["email-changed"] === "1" ? <p className={styles.status} role="status">Email changed successfully. Use your new email the next time you sign in.</p> : null;
}

export default function ProfilePage({ searchParams }: { searchParams: Promise<{ "email-changed"?: string }> }) {
  return (
    <div className={styles.page}>
      <h1>Profile</h1>
      <Suspense><EmailChangeNotice searchParams={searchParams} /></Suspense>
      <Suspense fallback={<ProfileStatus>Loading your profile…</ProfileStatus>}>
        <ProfileContent />
      </Suspense>
    </div>
  );
}
