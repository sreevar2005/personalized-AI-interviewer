import { useEffect, useRef, useState } from "react";
import { Canvas } from "@react-three/fiber";
import { Bloom, EffectComposer } from "@react-three/postprocessing";
import Orb, { OrbState } from "./Orb";
import Particles from "./components/Particles";
import TopNav from "./components/TopNav";
import SettingsPanel from "./components/SettingsPanel";
import { useAudioAmplitude } from "./useAudioAmplitude";
import { useMicCapture } from "./useMicCapture";
import { useTheme } from "./theme";
import * as api from "./api";
import type {
  Answer,
  EvaluationResult,
  Question,
  Settings,
  VoiceName,
} from "./types";

type Phase =
  | "setup"
  | "loading"
  | "speaking"
  | "listening"
  | "transcribing"
  | "complete";

const DEFAULT_SETTINGS = {
  voice: "nova" as VoiceName,
  numQuestions: 5,
};

export default function App() {
  const { theme, setTheme } = useTheme();

  const [settings, setSettings] = useState<Settings>({
    theme,
    voice: DEFAULT_SETTINGS.voice,
    numQuestions: DEFAULT_SETTINGS.numQuestions,
  });
  const [settingsOpen, setSettingsOpen] = useState(false);

  // Sync the theme from settings panel into the theme hook.
  useEffect(() => {
    if (settings.theme !== theme) setTheme(settings.theme);
  }, [settings.theme, theme, setTheme]);
  // Pull live theme into settings panel state too.
  useEffect(() => {
    if (theme !== settings.theme) setSettings((s) => ({ ...s, theme }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [theme]);

  const [phase, setPhase] = useState<Phase>("setup");
  const [resumeText, setResumeText] = useState<string>("");
  const [resumeName, setResumeName] = useState<string>("");
  const [questions, setQuestions] = useState<Question[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState<Answer[]>([]);
  // Per-question evaluations, keyed by question id. Pending entries are undefined.
  const [evaluations, setEvaluations] = useState<Record<number, EvaluationResult>>(
    {},
  );
  const [subtitle, setSubtitle] = useState<string>("");
  const [inlineFeedback, setInlineFeedback] = useState<EvaluationResult | null>(
    null,
  );
  const [error, setError] = useState<string | null>(null);

  const audioRef = useRef<HTMLAudioElement>(null);
  const { amplitudeRef, prepare } = useAudioAmplitude();
  const mic = useMicCapture();

  const orbState: OrbState =
    phase === "speaking"
      ? "speaking"
      : phase === "listening"
        ? "listening"
        : "idle";
  const interviewActive = phase !== "setup" && phase !== "complete";

  // ---------------- Helpers ----------------

  const speak = async (text: string): Promise<void> => {
    const audio = audioRef.current;
    if (!audio) return;
    await prepare(audio);
    setSubtitle(text);
    const blob = await api.tts(text, settings.voice);
    const url = URL.createObjectURL(blob);
    return new Promise<void>((resolve, reject) => {
      audio.src = url;
      const cleanup = () => URL.revokeObjectURL(url);
      audio.onended = () => {
        cleanup();
        resolve();
      };
      audio.onerror = () => {
        cleanup();
        reject(new Error("Audio playback failed"));
      };
      audio.play().catch((e) => {
        cleanup();
        reject(e);
      });
    });
  };

  // ---------------- Resume upload ----------------

  const handleResumeUpload = async (file: File) => {
    setError(null);
    setPhase("loading");
    try {
      const result = await api.uploadResume(file);
      setResumeText(result.extracted_text);
      setResumeName(result.filename);
      setPhase("setup");
    } catch (e) {
      setError(`Resume upload failed: ${describeError(e)}`);
      setPhase("setup");
    }
  };

  // ---------------- Begin interview ----------------

  const beginInterview = async () => {
    if (!resumeText) return;
    setError(null);

    try {
      await mic.requestMic();
    } catch (e) {
      setError(`Microphone access denied: ${describeError(e)}`);
      return;
    }

    setPhase("loading");
    let qs: Question[];
    try {
      const result = await api.generateQuestions(resumeText, settings.numQuestions);
      qs = result.questions;
      setQuestions(qs);
      setAnswers([]);
      setEvaluations({});
      setCurrentIdx(0);
    } catch (e) {
      setError(`Couldn't generate questions: ${describeError(e)}`);
      setPhase("setup");
      return;
    }

    try {
      setPhase("speaking");
      await speak(
        "Hi! Let's begin. I have a few questions about your background — take your time and be specific in your answers.",
      );
      await askQuestion(0, qs);
    } catch (e) {
      setError(describeError(e));
      setPhase("setup");
    }
  };

  // ---------------- Ask question ----------------

  const askQuestion = async (idx: number, qs: Question[]) => {
    if (idx >= qs.length) {
      setPhase("speaking");
      try {
        await speak(
          "That's all the questions I have. Thank you for your time. Your full transcript and feedback are below.",
        );
      } catch (_e) {
        /* still go to complete */
      }
      setSubtitle("");
      setInlineFeedback(null);
      setPhase("complete");
      return;
    }

    setCurrentIdx(idx);
    const q = qs[idx];
    setPhase("speaking");
    await speak(`Question ${idx + 1}. ${q.question}`);

    setPhase("listening");
    setSubtitle("Listening — tap Done when you've finished.");
    try {
      mic.startRecording();
    } catch (e) {
      setError(`Couldn't start recording: ${describeError(e)}`);
      setPhase("setup");
    }
  };

  // ---------------- Finish answer ----------------

  const finishAnswer = async () => {
    if (phase !== "listening") return;
    setPhase("transcribing");
    setSubtitle("Transcribing…");
    setInlineFeedback(null);

    let audioBlob: Blob;
    try {
      audioBlob = await mic.stopRecording();
    } catch (e) {
      setError(`Recording error: ${describeError(e)}`);
      setPhase("listening");
      return;
    }

    let text: string;
    try {
      const result = await api.transcribeAudio(audioBlob, mic.pickFilename());
      text = result.text;
    } catch (e) {
      setError(`Transcription failed: ${describeError(e)}`);
      setPhase("listening");
      mic.startRecording();
      return;
    }

    const q = questions[currentIdx];
    setAnswers((prev) => [...prev, { qid: q.id, text }]);
    setSubtitle(`You said: "${text}"`);

    // Fire evaluation in the background — no await.
    api
      .evaluateAnswer(q.question, text, resumeText)
      .then((ev) => {
        setEvaluations((prev) => ({ ...prev, [q.id]: ev }));
        // If we're still showing the "you said" overlay, surface a quick tip.
        setInlineFeedback((prev) => prev ?? ev);
      })
      .catch((e) => {
        // Eval is best-effort — log but don't disrupt flow.
        console.warn("evaluation failed", e);
      });

    // Brief pause so the user reads their transcript / sees inline feedback.
    await new Promise((r) => setTimeout(r, 2200));
    setInlineFeedback(null);

    await askQuestion(currentIdx + 1, questions);
  };

  // ---------------- Reset ----------------

  const reset = () => {
    mic.release();
    setPhase("setup");
    setResumeText("");
    setResumeName("");
    setQuestions([]);
    setAnswers([]);
    setEvaluations({});
    setCurrentIdx(0);
    setSubtitle("");
    setInlineFeedback(null);
    setError(null);
  };

  // ---------------- Render ----------------

  const progressLabel =
    questions.length > 0 ? `${currentIdx + 1} / ${questions.length}` : "";
  const overallScore = (() => {
    const evs = Object.values(evaluations);
    if (evs.length === 0) return null;
    return evs.reduce((s, e) => s + e.score, 0) / evs.length;
  })();

  return (
    <>
      <TopNav
        theme={theme}
        onToggleTheme={() =>
          setSettings((s) => ({ ...s, theme: s.theme === "dark" ? "light" : "dark" }))
        }
        onOpenSettings={() => setSettingsOpen(true)}
      />

      <SettingsPanel
        open={settingsOpen}
        settings={settings}
        onChange={setSettings}
        onClose={() => setSettingsOpen(false)}
        disabled={interviewActive}
      />

      <div className="status-pill">
        <span className={`status-dot ${phase}`} />
        <span className="status-text">
          {phase === "setup" && "ready"}
          {phase === "loading" && "loading…"}
          {phase === "speaking" && (questions.length > 0 ? `Q ${progressLabel}` : "introducing")}
          {phase === "listening" && `listening · Q ${progressLabel}`}
          {phase === "transcribing" && "transcribing"}
          {phase === "complete" && "complete"}
        </span>
      </div>

      {subtitle && phase !== "complete" && (
        <div className="subtitle">
          <span>{subtitle}</span>
        </div>
      )}

      {inlineFeedback && (
        <div className="inline-feedback">
          <div className="inline-feedback-score">
            <span className="big-score">{inlineFeedback.score.toFixed(1)}</span>
            <span className="score-suffix">/10</span>
          </div>
          <div className="inline-feedback-summary">{inlineFeedback.summary}</div>
        </div>
      )}

      <Canvas
        camera={{ position: [0, 0, 3.4], fov: 45 }}
        gl={{ antialias: true, alpha: true }}
      >
        <ambientLight intensity={theme === "dark" ? 0.4 : 0.8} />
        <pointLight position={[5, 5, 5]} intensity={0.6} />
        <Particles
          count={140}
          radius={6}
          color={theme === "dark" ? "#a070ff" : "#d090ff"}
          size={theme === "dark" ? 0.06 : 0.05}
        />
        <Orb state={orbState} amplitudeRef={amplitudeRef} />
        <EffectComposer>
          <Bloom
            intensity={theme === "dark" ? 0.85 : 0.55}
            luminanceThreshold={0.45}
            luminanceSmoothing={0.9}
            mipmapBlur
          />
        </EffectComposer>
      </Canvas>

      <audio ref={audioRef} hidden />

      {/* ---------- Setup ---------- */}
      {phase === "setup" && (
        <div className="setup-panel">
          {!resumeText ? (
            <>
              <h1 className="hero-title">Voice interview, made personal.</h1>
              <p className="hero-sub">
                Upload your resume and have a real conversation with an AI interviewer.
              </p>
              <label className="upload-btn">
                <input
                  type="file"
                  accept="application/pdf,.pdf"
                  onChange={(e) =>
                    e.target.files?.[0] && handleResumeUpload(e.target.files[0])
                  }
                  hidden
                />
                <span className="upload-icon">📄</span>
                Choose resume PDF
              </label>
            </>
          ) : (
            <>
              <div className="resume-card">
                <span className="resume-icon">📄</span>
                <div>
                  <div className="resume-title">{resumeName}</div>
                  <div className="resume-meta">
                    {settings.numQuestions} questions · voice:{" "}
                    <strong>{settings.voice}</strong>
                  </div>
                </div>
              </div>
              <div className="setup-actions">
                <label className="btn ghost">
                  <input
                    type="file"
                    accept="application/pdf,.pdf"
                    onChange={(e) =>
                      e.target.files?.[0] && handleResumeUpload(e.target.files[0])
                    }
                    hidden
                  />
                  Replace
                </label>
                <button onClick={beginInterview} className="btn primary">
                  Begin interview →
                </button>
              </div>
            </>
          )}
        </div>
      )}

      {/* ---------- Listening ---------- */}
      {phase === "listening" && (
        <div className="bottom-controls">
          <button onClick={finishAnswer} className="btn primary pulse">
            ✓ Done answering
          </button>
        </div>
      )}

      {/* ---------- Complete ---------- */}
      {phase === "complete" && (
        <div className="summary-panel">
          <div className="summary-header">
            <h2>Interview complete</h2>
            <p className="summary-sub">
              You answered {answers.length} of {questions.length} questions.
            </p>
            {overallScore !== null && (
              <div className="overall-score">
                <span className="overall-score-num">
                  {overallScore.toFixed(1)}
                </span>
                <span className="overall-score-suffix">/10 average</span>
              </div>
            )}
          </div>

          <div className="summary-cards">
            {answers.map((a, i) => {
              const q = questions.find((x) => x.id === a.qid);
              const ev = evaluations[a.qid];
              return (
                <div key={a.qid} className="answer-card">
                  <div className="answer-card-header">
                    <span className="qbadge">Q{i + 1}</span>
                    <span className="qtag">{q?.category}</span>
                    {ev && (
                      <span className={`qscore ${scoreClass(ev.score)}`}>
                        {ev.score.toFixed(1)}
                      </span>
                    )}
                  </div>
                  <div className="qtext">{q?.question}</div>
                  <div className="atext">
                    <em>You said:</em> {a.text || "(no answer captured)"}
                  </div>

                  {ev ? (
                    <div className="feedback">
                      <div className="feedback-summary">{ev.summary}</div>
                      <div className="feedback-grid">
                        <div>
                          <div className="feedback-label">✦ Strengths</div>
                          <ul>
                            {ev.strengths.map((s, j) => (
                              <li key={j}>{s}</li>
                            ))}
                          </ul>
                        </div>
                        <div>
                          <div className="feedback-label">↑ Tips to improve</div>
                          <ul>
                            {ev.improvements.map((s, j) => (
                              <li key={j}>{s}</li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="feedback-pending">
                      <span className="dot" /> Generating feedback…
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          <button onClick={reset} className="btn primary" style={{ marginTop: 32 }}>
            Start over
          </button>
        </div>
      )}

      {error && (
        <div className="error">
          {error}
          <button className="error-close" onClick={() => setError(null)}>
            ✕
          </button>
        </div>
      )}
    </>
  );
}

function describeError(e: unknown): string {
  if (e instanceof Error) return e.message;
  return String(e);
}

function scoreClass(score: number): string {
  if (score >= 7.5) return "good";
  if (score >= 5) return "ok";
  return "low";
}
