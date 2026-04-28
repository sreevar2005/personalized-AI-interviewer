export interface Question {
  id: number;
  category: "technical" | "behavioral" | "experience";
  question: string;
  rationale: string;
}

export interface Answer {
  qid: number;
  text: string;
}

export interface ResumeUploadResult {
  filename: string;
  text_length: number;
  text_preview: string;
  extracted_text: string;
}

export interface TranscriptionResult {
  text: string;
  filename: string;
}

export interface EvaluationResult {
  score: number;
  similarity: number;
  strengths: string[];
  improvements: string[];
  summary: string;
  ideal_answer_preview: string;
}

export type Theme = "dark" | "light";

export type VoiceName = "alloy" | "echo" | "fable" | "onyx" | "nova" | "shimmer";

export interface Settings {
  theme: Theme;
  voice: VoiceName;
  numQuestions: number;
}
