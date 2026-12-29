import { JsonLd } from "@/components/json-ld"
import { SITE_URL, SITE_NAME, SITE_DESCRIPTION, pageMetadata } from "@/lib/seo"

// Keep the dashboard's personalized rendered page in this browser's router
// cache for two minutes. Its Django fetches remain uncached on the server;
// quiz/study/account mutations invalidate the router cache as before.
// Scope this to the dashboard rather than caching every dynamic page.
export const unstable_dynamicStaleTime = 120;

export const metadata = { ...pageMetadata("UCI ICS 31, 32 & 33 Study Hub", SITE_DESCRIPTION, "/"), title: { absolute: "999 HUB | UCI ICS 31, 32 & 33 Study Hub" } };
import { DashboardWelcome } from "@/components/dashboard-welcome"
import { Suspense } from "react"
import { CourseProgressPanel } from "@/components/course-progress-panel"
import { RecentLessons } from "@/components/recent-sections"
import { StudyLog } from "@/components/study-log"
import { QuizOverview } from "@/components/quiz-overview"
export default function Dashboard() {
  return (
    <div className="dashboard">
      <JsonLd data={{ "@context": "https://schema.org", "@graph": [
        { "@type": "WebSite", "@id": `${SITE_URL}/#website`, url: SITE_URL, name: SITE_NAME, description: SITE_DESCRIPTION, publisher: { "@id": `${SITE_URL}/#organization` } },
        { "@type": "Organization", "@id": `${SITE_URL}/#organization`, name: SITE_NAME, url: SITE_URL, logo: `${SITE_URL}/brand/999hub-logo.png`, description: "Independent student learning platform." },
      ] }} />
      <div className="dashboard-intro">
        <Suspense fallback={<h1 className="dashboard-welcome">Welcome Anteater!</h1>}>
          <DashboardWelcome />
        </Suspense>
      </div>

      <div className="dashboard-grid">
        <Suspense fallback={<div className="dashboard-card dashboard-loading-card" role="status">Loading progress…</div>}>
          <CourseProgressPanel />
        </Suspense >
        <Suspense fallback={<div className="dashboard-card dashboard-loading-card" role="status">Loading recent lessons…</div>}>
          <RecentLessons />
        </Suspense>
        <Suspense fallback={<div className="dashboard-card dashboard-loading-card" role="status">Loading study activity…</div>}>
          <StudyLog />
        </Suspense>
      </div>
      <Suspense fallback={<div className="dashboard-card" role="status">Loading quizzes…</div>}>
        <QuizOverview />
      </Suspense>
    </div>
  )
}
