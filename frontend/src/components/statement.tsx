import { copyFor } from "../lib/copy";
import type { Language } from "../lib/language";
import styles from "./statement.module.css";

// The What-if statement in the page language, always visible in the What-if panel (the envelope's raw statement is
// never printed).
export function Statement({ language }: { language: Language }) {
  return <p className={styles.statement}>{copyFor(language).whatifStatement}</p>;
}
