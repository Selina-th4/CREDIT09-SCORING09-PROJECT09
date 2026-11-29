"use client";

import { THEME_TOGGLE_LABEL } from "../lib/copy";
import styles from "./theme-toggle.module.css";

// The storage key of the theme choice, the only theme value kept in browser storage.
export const THEME_STORAGE_KEY = "credit09-theme";

function isDarkNow(): boolean {
  const chosen = document.documentElement.getAttribute("data-theme");
  if (chosen === "dark" || chosen === "light") {
    return chosen === "dark";
  }
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

// Switches between the light and dark themes by the data-theme attribute of the root element.
export function ThemeToggle() {
  const toggle = (): void => {
    const next = isDarkNow() ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try {
      window.localStorage.setItem(THEME_STORAGE_KEY, next);
    } catch {
      // Storage can be blocked; the theme still applies to this page.
    }
  };
  return (
    <button type="button" className={styles.toggle} onClick={toggle} aria-label={THEME_TOGGLE_LABEL}
      title={THEME_TOGGLE_LABEL}>
      <svg width="18" height="18" viewBox="0 0 20 20" fill="none" aria-hidden="true">
        <path d="M16 12.5A6.5 6.5 0 017.5 4a6.5 6.5 0 108.5 8.5z" stroke="currentColor" strokeWidth="1.6"
          strokeLinejoin="round" />
      </svg>
    </button>
  );
}
