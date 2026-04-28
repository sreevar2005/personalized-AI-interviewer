import type {
  EvaluationResult,
  Question,
  ResumeUploadResult,
  TranscriptionResult,
  VoiceName,
} from "./types";

const BACKEND =
  (import.meta.env.VITE_BACKEND_URL as string | undefined) ??
  "http://127.0.0.1:8000";

async function ok(r: Response): Promise<Response> {
  if (!r.ok) {
    const detail = await r.text().catch(() => "");
    throw new Error(`${r.status}: ${detail || r.statusText}`);
  }
  return r;
}

export async function uploadResume(file: File): Promise<ResumeUploadResult> {
  const fd = new FormData();
  fd.append("file", file, file.name);
  const r = await fetch(`${BACKEND}/resume/upload`, { method: "POST", body: fd });
  return (await ok(r)).json();
}

export async function generateQuestions(
  resumeText: string,
  numQuestions = 5,
): Promise<{ questions: Question[] }> {
  const r = await fetch(`${BACKEND}/interview/questions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ resume_text: resumeText, num_questions: numQuestions }),
  });
  return (await ok(r)).json();
}

export async function tts(text: string, voice: VoiceName = "nova"): Promise<Blob> {
  const r = await fetch(`${BACKEND}/voice/tts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, voice }),
  });
  return (await ok(r)).blob();
}

export async function transcribeAudio(
  audioBlob: Blob,
  filename = "answer.webm",
): Promise<TranscriptionResult> {
  const fd = new FormData();
  fd.append("file", audioBlob, filename);
  const r = await fetch(`${BACKEND}/audio/transcribe`, { method: "POST", body: fd });
  return (await ok(r)).json();
}

export async function evaluateAnswer(
  question: string,
  userAnswer: string,
  resumeText: string,
): Promise<EvaluationResult> {
  const r = await fetch(`${BACKEND}/interview/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      user_answer: userAnswer,
      resume_text: resumeText,
    }),
  });
  return (await ok(r)).json();
}
