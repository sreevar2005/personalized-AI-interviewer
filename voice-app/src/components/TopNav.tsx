import type { Theme } from "../types";

interface Props {
  theme: Theme;
  onToggleTheme: () => void;
  onOpenSettings: () => void;
}

export default function TopNav({ theme, onToggleTheme, onOpenSettings }: Props) {
  return (
    <header className="topnav">
      <div className="brand">
        <span className="brand-mark">◆</span>
        <span className="brand-text">HireSense AI</span>
      </div>

      <div className="topnav-actions">
        <button
          className="icon-btn"
          onClick={onToggleTheme}
          title={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
          aria-label="Toggle theme"
        >
          {theme === "dark" ? "☀" : "☾"}
        </button>
        <button
          className="icon-btn"
          onClick={onOpenSettings}
          title="Settings"
          aria-label="Open settings"
        >
          ⚙
        </button>
      </div>
    </header>
  );
}
