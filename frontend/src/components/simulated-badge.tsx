import { SIMULATED_BADGE } from "../lib/copy";
import styles from "./simulated-badge.module.css";

// The "Mô phỏng" badge, shown beside every score and limit with no condition.
export function SimulatedBadge() {
  return <span className={styles.badge}>{SIMULATED_BADGE}</span>;
}
