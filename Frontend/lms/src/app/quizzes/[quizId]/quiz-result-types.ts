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
};
