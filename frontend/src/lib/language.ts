// The page language: Vietnamese by default, English when the language cookie says so. The cookie holds a display
// choice only; any other value, or none, means Vietnamese.

export type Language = "vi" | "en";

export const LANGUAGE_COOKIE = "credit09-lang";
export const DEFAULT_LANGUAGE: Language = "vi";

// One year, in seconds, as the cookie's Max-Age.
const COOKIE_MAX_AGE = "31536000";

export function readLanguage(value: string | null | undefined): Language {
  return value === "en" ? "en" : DEFAULT_LANGUAGE;
}

// The language held in a document cookie string (used by the client pages that cannot read it on the server).
export function languageFromCookieText(cookieText: string): Language {
  const entry = cookieText.split(";").map((part) => part.trim().split("=")).find((pair) => pair[0] === LANGUAGE_COOKIE);
  return readLanguage(entry?.[1]);
}

// The cookie text the settings menu writes for a chosen language.
export function languageCookieText(language: Language): string {
  return `${LANGUAGE_COOKIE}=${language}; Path=/; Max-Age=${COOKIE_MAX_AGE}; SameSite=Lax`;
}
