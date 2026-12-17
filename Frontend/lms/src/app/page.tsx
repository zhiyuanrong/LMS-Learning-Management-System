import { DashboardWelcome } from "@/components/dashboard-welcome"
import { Suspense } from "react"
import { CourseProgressPanel } from "@/components/course-progress-panel"
import { RecentLessons } from "@/components/recent-sections"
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
