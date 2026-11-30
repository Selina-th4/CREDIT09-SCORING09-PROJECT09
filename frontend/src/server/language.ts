import "server-only";

import { cookies } from "next/headers";

import { type Language, LANGUAGE_COOKIE, readLanguage } from "../lib/language";

// The page language of this request, read from the language cookie on the server so the first paint is in it.
export async function pageLanguage(): Promise<Language> {
  const store = await cookies();
  return readLanguage(store.get(LANGUAGE_COOKIE)?.value);
}
