import { copyFor } from "../lib/copy";
import type { Language } from "../lib/language";
import styles from "./simulated-badge.module.css";

// The "Mô phỏng" badge ("Simulated" in English), shown beside every score and limit with no condition.
export function SimulatedBadge({ language }: { language: Language }) {
  return <span className={styles.badge}>{copyFor(language).simulatedBadge}</span>;
}
