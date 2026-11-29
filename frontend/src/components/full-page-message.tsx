import type { ReactNode } from "react";

import styles from "./full-page-message.module.css";

// A whole-page state (unreachable, not ready, not found, system fault, render error): one heading, one sentence of
// the copy module, and an optional action. No detail of the cause is shown.
export function FullPageMessage({
  heading,
  sentence,
  action,
  alert = false,
}: {
  heading: string;
  sentence?: string;
  action?: ReactNode;
  alert?: boolean;
}) {
  return (
    <main className={styles.wrap}>
      <section className={styles.card}>
        <h1 className={styles.heading}>{heading}</h1>
        {sentence === undefined ? null : (
          <p className={styles.sentence} role={alert ? "alert" : undefined}>{sentence}</p>
        )}
        {action === undefined ? null : <div className={styles.action}>{action}</div>}
      </section>
    </main>
  );
}
