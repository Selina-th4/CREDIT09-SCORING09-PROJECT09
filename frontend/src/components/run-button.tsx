import { RUN_LABEL } from "../lib/copy";
import styles from "./run-button.module.css";

// The run button of the What-if form: a submit button, busy while a request is pending. The form sends no second
// request while busy; the label stays and the busy state is announced by aria-busy.
export function RunButton({ busy }: { busy: boolean }) {
  return (
    <button type="submit" className={`${styles.button} ${busy ? styles.busy : ""}`} aria-busy={busy}
      aria-disabled={busy}>
      {busy ? <span className={styles.spinner} aria-hidden="true" /> : null}
      <span>{RUN_LABEL}</span>
    </button>
  );
}
