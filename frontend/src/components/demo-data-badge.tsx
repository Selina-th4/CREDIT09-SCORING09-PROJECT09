import { DEMO_DATA_BADGE } from "../lib/copy";
import styles from "./demo-data-badge.module.css";

// The "Dữ liệu minh hoạ" badge, on every synthetic profile and on every fixture screen.
export function DemoDataBadge() {
  return <span className={styles.badge}>{DEMO_DATA_BADGE}</span>;
}
