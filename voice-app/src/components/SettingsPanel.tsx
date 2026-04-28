import type { Settings, Theme, VoiceName } from "../types";

interface Props {
  open: boolean;
  settings: Settings;
  onChange: (s: Settings) => void;
  onClose: () => void;
  disabled?: boolean;
}

const VOICES: { id: VoiceName; label: string; hint: string }[] = [
  { id: "nova", label: "Nova", hint: "warm, conversational" },
  { id: "shimmer", label: "Shimmer", hint: "bright, clear" },
  { id: "alloy", label: "Alloy", hint: "neutral, balanced" },
  { id: "echo", label: "Echo", hint: "low, calm" },
  { id: "fable", label: "Fable", hint: "expressive, British" },
  { id: "onyx", label: "Onyx", hint: "deep, formal" },
];

export default function SettingsPanel({
  open,
  settings,
  onChange,
  onClose,
  disabled = false,
}: Props) {
  const setVoice = (voice: VoiceName) => onChange({ ...settings, voice });
  const setTheme = (theme: Theme) => onChange({ ...settings, theme });
  const setNum = (numQuestions: number) =>
    onChange({ ...settings, numQuestions });

  return (
    <>
      <div
        className={`settings-backdrop ${open ? "open" : ""}`}
        onClick={onClose}
      />
      <aside className={`settings-drawer ${open ? "open" : ""}`}>
        <div className="settings-header">
          <h3>Settings</h3>
          <button className="icon-btn" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>

        <section className="settings-section">
          <label className="settings-label">Theme</label>
          <div className="seg">
            <button
              className={`seg-btn ${settings.theme === "dark" ? "active" : ""}`}
              onClick={() => setTheme("dark")}
            >
              ☾ Dark
            </button>
            <button
              className={`seg-btn ${settings.theme === "light" ? "active" : ""}`}
              onClick={() => setTheme("light")}
            >
              ☀ Light
            </button>
          </div>
        </section>

        <section className="settings-section">
          <label className="settings-label">
            Interviewer voice
            <span className="settings-hint">
              {VOICES.find((v) => v.id === settings.voice)?.hint}
            </span>
          </label>
          <div className="voice-grid">
            {VOICES.map((v) => (
              <button
                key={v.id}
                className={`voice-chip ${settings.voice === v.id ? "active" : ""}`}
                onClick={() => setVoice(v.id)}
                disabled={disabled}
              >
                {v.label}
              </button>
            ))}
          </div>
        </section>

        <section className="settings-section">
          <label className="settings-label">
            Number of questions
            <span className="settings-hint">{settings.numQuestions}</span>
          </label>
          <input
            type="range"
            min={3}
            max={10}
            value={settings.numQuestions}
            onChange={(e) => setNum(Number(e.target.value))}
            disabled={disabled}
            className="settings-range"
          />
        </section>

        {disabled && (
          <p className="settings-locked">
            Voice + question count locked while an interview is running.
          </p>
        )}
      </aside>
    </>
  );
}
