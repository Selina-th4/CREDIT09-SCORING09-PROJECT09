import { copyFor } from "../lib/copy";
import type { Language } from "../lib/language";
import styles from "./footer.module.css";

// The footer statement of every page and the footnote of the amount unit, in the page language.
export function Footer({ language }: { language: Language }) {
  const copy = copyFor(language);
  return (
    <footer className={styles.footer}>
      <div className={styles.inner}>
        <p className={styles.statement}>{copy.footerStatement}</p>
        <p className={styles.note}>{copy.amountUnitNote}</p>
      </div>
    </footer>
  );
}
