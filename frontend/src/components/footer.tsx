import { AMOUNT_UNIT_NOTE, FOOTER_STATEMENT } from "../lib/copy";
import styles from "./footer.module.css";

// The footer statement of every page and the footnote of the amount unit.
export function Footer() {
  return (
    <footer className={styles.footer}>
      <div className={styles.inner}>
        <p className={styles.statement}>{FOOTER_STATEMENT}</p>
        <p className={styles.note}>{AMOUNT_UNIT_NOTE}</p>
      </div>
    </footer>
  );
}
