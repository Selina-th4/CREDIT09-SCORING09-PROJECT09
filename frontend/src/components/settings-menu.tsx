"use client";

import { useRouter } from "next/navigation";
import { type FocusEvent, type KeyboardEvent, useEffect, useId, useRef, useState } from "react";

import { copyFor, LANGUAGE_NAMES } from "../lib/copy";
import { type Language, languageCookieText } from "../lib/language";
import styles from "./settings-menu.module.css";

// The storage key of the theme choice, the only theme value kept in browser storage (the key the layout reads).
export const THEME_STORAGE_KEY = "credit09-theme";

type Theme = "light" | "dark";

const LANGUAGES: readonly Language[] = ["vi", "en"];
const THEMES: readonly Theme[] = ["light", "dark"];

function currentTheme(): Theme {
  const chosen = document.documentElement.getAttribute("data-theme");
  if (chosen === "dark" || chosen === "light") {
    return chosen;
  }
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

// The settings menu of the top bar (disclosure pattern): the page language, kept in a cookie the server reads, and
// the light or dark theme, kept in browser storage. A language change refreshes the server components in place, so
// client state such as typed What-if values stays. Escape closes the panel and returns the focus to the button.
export function SettingsMenu({ language }: { language: Language }) {
  const copy = copyFor(language);
  const router = useRouter();
  const [open, setOpen] = useState(false);
  const [theme, setTheme] = useState<Theme | null>(null);
  // The chosen language, checked at once when clicked; it follows the page language when the page renders again.
  const [chosen, setChosen] = useState<Language>(language);
  const root = useRef<HTMLDivElement>(null);
  const button = useRef<HTMLButtonElement>(null);
  const panelId = useId();

  useEffect(() => {
    setChosen(language);
  }, [language]);

  useEffect(() => {
    if (!open) {
      return undefined;
    }
    setTheme(currentTheme());
    const outside = (event: PointerEvent): void => {
      if (root.current !== null && !root.current.contains(event.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("pointerdown", outside);
    return () => document.removeEventListener("pointerdown", outside);
  }, [open]);

  const onKeyDown = (event: KeyboardEvent<HTMLDivElement>): void => {
    if (event.key === "Escape" && open) {
      event.preventDefault();
      setOpen(false);
      button.current?.focus();
    }
  };

  // Focus moving to an element outside the menu (Tab out) closes the panel.
  const onBlur = (event: FocusEvent<HTMLDivElement>): void => {
    const next = event.relatedTarget;
    if (open && next !== null && root.current !== null && !root.current.contains(next)) {
      setOpen(false);
    }
  };

  const chooseLanguage = (next: Language): void => {
    if (next === chosen) {
      return;
    }
    setChosen(next);
    document.cookie = languageCookieText(next);
    router.refresh();
  };

  const chooseTheme = (next: Theme): void => {
    document.documentElement.setAttribute("data-theme", next);
    try {
      window.localStorage.setItem(THEME_STORAGE_KEY, next);
    } catch {
      // Storage can be blocked; the theme still applies to this page.
    }
    setTheme(next);
  };

  const themeName = (option: Theme): string => (option === "light" ? copy.themeLight : copy.themeDark);

  return (
    <div ref={root} className={styles.menu} onKeyDown={onKeyDown} onBlur={onBlur}>
      <button ref={button} type="button" className={styles.button} aria-expanded={open} aria-controls={panelId}
        onClick={() => setOpen(!open)}>
        <svg width="18" height="18" viewBox="0 0 20 20" fill="none" aria-hidden="true">
          <circle cx="10" cy="10" r="2.6" stroke="currentColor" strokeWidth="1.6" />
          <path d="M10 2.5v2.2M10 15.3v2.2M17.5 10h-2.2M4.7 10H2.5M15.3 4.7l-1.6 1.6M6.3 13.7l-1.6 1.6M15.3 15.3l-1.6-1.6M6.3 6.3L4.7 4.7"
            stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
        </svg>
        <span>{copy.settingsButton}</span>
      </button>
      <div id={panelId} className={styles.panel} hidden={!open}>
        <fieldset className={styles.group}>
          <legend className={styles.legend}>{copy.languageLegend}</legend>
          {LANGUAGES.map((option) => (
            <label key={option} className={styles.option}>
              <input type="radio" name={`${panelId}-ngon-ngu`} value={option} checked={chosen === option}
                onChange={() => chooseLanguage(option)} />
              <span lang={option}>{LANGUAGE_NAMES[option]}</span>
            </label>
          ))}
        </fieldset>
        <fieldset className={styles.group}>
          <legend className={styles.legend}>{copy.themeLegend}</legend>
          {THEMES.map((option) => (
            <label key={option} className={styles.option}>
              <input type="radio" name={`${panelId}-giao-dien`} value={option} checked={theme === option}
                onChange={() => chooseTheme(option)} />
              <span>{themeName(option)}</span>
            </label>
          ))}
        </fieldset>
      </div>
    </div>
  );
}
