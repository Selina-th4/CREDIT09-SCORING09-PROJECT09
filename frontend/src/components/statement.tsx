import { WHATIF_STATEMENT } from "../lib/copy";
import styles from "./statement.module.css";

// The What-if statement of UI/UX section 10, always visible in the What-if panel (the envelope's raw statement is
// never printed).
export function Statement() {
  return <p className={styles.statement}>{WHATIF_STATEMENT}</p>;
}
