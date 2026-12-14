import { Suspense } from "react";
import { QuizOverview } from "@/components/quiz-overview";

export default function QuizzesPage() {
  return (
    <Suspense fallback={<p>Loading quizzes…</p>}>
      <QuizOverview showAll />
    </Suspense>
  );
}
