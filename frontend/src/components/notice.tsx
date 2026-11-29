import type { ReactNode } from "react";

import { WARNING_LEAD } from "../lib/copy";
import styles from "./notice.module.css";

export type NoticeKind = "info" | "warning" | "refusal";

// One notice: an information line, a warning (led by its word, so it is not told by colour alone) or a refusal
// (announced as an alert). The sentence comes from the copy module.
export function Notice({ kind, children, id }: { kind: NoticeKind; children: ReactNode; id?: string }) {
  return (
    <div id={id} className={`${styles.notice} ${styles[kind]}`} role={kind === "refusal" ? "alert" : undefined}
      tabIndex={kind === "refusal" ? -1 : undefined}>
      {kind === "warning" ? <strong className={styles.lead}>{WARNING_LEAD}</strong> : null}
      <span>{children}</span>
    </div>
  );
}
