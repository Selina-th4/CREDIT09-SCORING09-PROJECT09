import type { ReactNode } from "react";

import { copyFor } from "../lib/copy";
import type { Language } from "../lib/language";
import styles from "./notice.module.css";

export type NoticeKind = "info" | "warning" | "refusal";

// One notice: an information line, a warning (led by its word, so it is not told by colour alone) or a refusal
// (announced as an alert). The sentence comes from the copy module.
export function Notice({ kind, children, id, language }: { kind: NoticeKind; children: ReactNode; id?: string; language: Language }) {
  return (
    <div id={id} className={`${styles.notice} ${styles[kind]}`} role={kind === "refusal" ? "alert" : undefined}
      tabIndex={kind === "refusal" ? -1 : undefined}>
      {kind === "warning" ? <strong className={styles.lead}>{copyFor(language).warningLead}</strong> : null}
      <span>{children}</span>
    </div>
  );
}
