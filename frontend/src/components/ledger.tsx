import type { AssessmentResult } from "../lib/api-types";
import { copyFor } from "../lib/copy";
import { formatAmount, formatScore } from "../lib/format";
import type { Language } from "../lib/language";
import { GradeChip } from "./grade-chip";
import styles from "./ledger.module.css";
import { SimulatedBadge } from "./simulated-badge";

// The verdict ledger: simulated score, grade and simulated limit, each a served field formatted by the formatting
// module in the page language, with the simulated badge beside the score and the limit.
export function Ledger({ result, mark, language }: { result: AssessmentResult; mark: boolean; language: Language }) {
  const copy = copyFor(language);
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const score = formatScore({ units: result.shown_score, decimals: result.decimals, approximate: result.approximate }, language);
  const limit = result.limit_excluded ? formatAmount(null, language) : formatAmount(result.limit, language);
  return (
    <section className={styles.ledger} aria-label={copy.scoreLabel}>
      <div className={styles.cell}>
        <h2 className={styles.label}>
          {copy.scoreLabel} <SimulatedBadge language={language} />
        </h2>
        <p className={styles.figure}>
          <span {...at("result.shown_score")}>{score}</span>
          <span className={styles.unit}>{copy.scoreUnit}</span>
        </p>
        {result.clipped ? <p className={styles.caption}>{copy.ledgerClippedSentence}</p> : null}
      </div>
      <div className={styles.cell}>
        <h2 className={styles.label}>{copy.gradeLabel}</h2>
        <GradeChip grade={result.grade_info} mark={mark} language={language} />
      </div>
      <div className={styles.cell}>
        <h2 className={styles.label}>
          {copy.limitLabel} <SimulatedBadge language={language} />
        </h2>
        <p className={styles.figure}>
          <span {...at("result.limit")}>{limit}</span>
        </p>
        {result.limit_excluded ? <p className={styles.caption}>{copy.ledgerLimitExcludedSentence}</p> : null}
      </div>
    </section>
  );
}
