import type { AssessmentResult } from "../lib/api-types";
import {
  GRADE_LABEL,
  LEDGER_CLIPPED_SENTENCE,
  LEDGER_LIMIT_EXCLUDED_SENTENCE,
  LIMIT_LABEL,
  SCORE_LABEL,
  SCORE_UNIT,
} from "../lib/copy";
import { formatAmount, formatScore } from "../lib/format";
import { GradeChip } from "./grade-chip";
import styles from "./ledger.module.css";
import { SimulatedBadge } from "./simulated-badge";

// The verdict ledger: simulated score, grade and simulated limit, each a served field formatted by the formatting
// module, with the "Mô phỏng" badge beside the score and the limit.
export function Ledger({ result, mark }: { result: AssessmentResult; mark: boolean }) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const score = formatScore({ units: result.shown_score, decimals: result.decimals, approximate: result.approximate });
  const limit = result.limit_excluded ? formatAmount(null) : formatAmount(result.limit);
  return (
    <section className={styles.ledger} aria-label={SCORE_LABEL}>
      <div className={styles.cell}>
        <h2 className={styles.label}>
          {SCORE_LABEL} <SimulatedBadge />
        </h2>
        <p className={styles.figure}>
          <span {...at("result.shown_score")}>{score}</span>
          <span className={styles.unit}>{SCORE_UNIT}</span>
        </p>
        {result.clipped ? <p className={styles.caption}>{LEDGER_CLIPPED_SENTENCE}</p> : null}
      </div>
      <div className={styles.cell}>
        <h2 className={styles.label}>{GRADE_LABEL}</h2>
        <GradeChip grade={result.grade_info} mark={mark} />
      </div>
      <div className={styles.cell}>
        <h2 className={styles.label}>
          {LIMIT_LABEL} <SimulatedBadge />
        </h2>
        <p className={styles.figure}>
          <span {...at("result.limit")}>{limit}</span>
        </p>
        {result.limit_excluded ? <p className={styles.caption}>{LEDGER_LIMIT_EXCLUDED_SENTENCE}</p> : null}
      </div>
    </section>
  );
}
