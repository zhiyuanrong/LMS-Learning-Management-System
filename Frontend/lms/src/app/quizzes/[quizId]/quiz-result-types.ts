export type QuestionResult = {
  id: number;
  status: "correct" | "incorrect" | "unanswered";
  selected_choice_id?: number | null;
  correct_choice_ids?: number[];
  explanation?: string;
  submitted_code?: string | null;
};

export type QuizResult = {
  correct: number;
  total: number;
  unanswered: number;
  mc_correct?: number;
  mc_total?: number;
  coding_correct?: number;
  coding_total?: number;
  question_results: QuestionResult[];
  sample_solutions?: Record<string, string>;
  sample_solution_explanations?: Record<string, string>;
};

// Older attempts preserved the score but not the individual answers.
export type LatestAttempt = QuizResult | { correct: number | null; total: number | null; sample_solutions?: Record<string, string>; sample_solution_explanations?: Record<string, string> };

export type GradingJob =
  | { id: number; status: "queued" | "running" }
  | { id: number; status: "completed"; result: QuizResult }
  | { id: number; status: "failed"; error: string; answers: Record<number, string> };
