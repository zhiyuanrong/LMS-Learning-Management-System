import { DashboardWelcome } from "@/components/dashboard-welcome"
import { Suspense } from "react"
import { CourseProgressPanel } from "@/components/course-progress-panel"
import { RecentSections } from "@/components/recent-sections"
import { StudyLog } from "@/components/study-log"
import { QuizOverview } from "@/components/quiz-overview"
export default function Dashboard() {
  return (
    <div className="dashboard">
      <div className="dashboard-intro">
        <Suspense fallback={<h1 className="dashboard-welcome">Welcome Anteater!</h1>}>
          <DashboardWelcome />
        </Suspense>
      </div>

      <div className="dashboard-grid">
        <Suspense fallback={<p>Loading progress…</p>}>
          <CourseProgressPanel />
        </Suspense >
        <Suspense fallback={<p>Loading recent sections...</p>}>
        <RecentSections />
        </Suspense>
        <Suspense fallback={<p>Loading study activity…</p>}>
          <StudyLog />
        </Suspense>
      </div>
      <Suspense fallback={<p>Loading QuizOverview</p>}>
       <QuizOverview />
      </Suspense>
    </div>
  )
}
