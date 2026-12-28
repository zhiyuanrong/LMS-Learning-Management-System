import { privateMetadata } from "@/lib/seo";
import { Suspense } from "react";
import { QuizOverview } from "@/components/quiz-overview";

export const metadata = { ...privateMetadata, title: "Quizzes" };

export default function QuizzesPage() {
  return (
    <Suspense fallback={<p>Loading quizzes…</p>}>
      <QuizOverview showAll />
    </Suspense>
  );
}
