import { copyFor } from "../lib/copy";
import type { Language } from "../lib/language";
import styles from "./demo-data-badge.module.css";

// The "Dữ liệu minh hoạ" badge ("Illustrative data" in English), on every synthetic profile and on every fixture screen.
export function DemoDataBadge({ language }: { language: Language }) {
  return <span className={styles.badge}>{copyFor(language).demoDataBadge}</span>;
}
