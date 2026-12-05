import type { AssessmentResult } from "../lib/api-types";
import { copyFor } from "../lib/copy";
import { formatAmount, formatNumber, formatScore } from "../lib/format";
import type { Language } from "../lib/language";
import { GradeChip } from "./grade-chip";
import styles from "./ledger.module.css";
import { SimulatedBadge } from "./simulated-badge";

const SCORE_LABEL_ID = "so-cai-diem";
const GRADE_LABEL_ID = "so-cai-bac";
const LIMIT_LABEL_ID = "so-cai-han-muc";

// One keyboard stop per figure at every width, named by its own cell label, so a figure that scrolls inside its
// cell on a phone can be moved by keyboard.
function stop(labelId: string) {
  return { role: "group", tabIndex: 0, "aria-labelledby": labelId } as const;
}

// The verdict ledger: simulated score, grade and simulated limit, each a served field formatted by the formatting
// module in the page language, with the simulated badge beside the score and the limit.
export function Ledger({ result, mark, language }: { result: AssessmentResult; mark: boolean; language: Language }) {
  const copy = copyFor(language);
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const score = formatScore({ units: result.shown_score, decimals: result.decimals, approximate: result.approximate }, language);
  // The limit prints its digits in the value element and its amount unit beside it, set like the score unit; an
  // excluded or empty limit prints the empty mark alone.
  const limitShown = !result.limit_excluded && result.limit !== null;
  const limit = limitShown ? formatNumber(result.limit, language) : formatAmount(null, language);
  return (
    <section className={styles.ledger} aria-label={copy.scoreLabel}>
      <div className={styles.cell}>
        <h2 id={SCORE_LABEL_ID} className={styles.label}>
          {copy.scoreLabel} <SimulatedBadge language={language} />
        </h2>
        <p className={styles.figure} {...stop(SCORE_LABEL_ID)}>
          <span {...at("result.shown_score")}>{score}</span>
          <span className={styles.unit}>&nbsp;{copy.scoreUnit}</span>
        </p>
        {result.clipped ? <p className={styles.caption}>{copy.ledgerClippedSentence}</p> : null}
      </div>
      <div className={styles.cell}>
        <h2 id={GRADE_LABEL_ID} className={styles.label}>{copy.gradeLabel}</h2>
        <div {...stop(GRADE_LABEL_ID)}>
          <GradeChip grade={result.grade_info} mark={mark} language={language} />
        </div>
      </div>
      <div className={styles.cell}>
        <h2 id={LIMIT_LABEL_ID} className={styles.label}>
          {copy.limitLabel} <SimulatedBadge language={language} />
        </h2>
        <p className={styles.figure} {...stop(LIMIT_LABEL_ID)}>
          <span {...at("result.limit")}>{limit}</span>
          {limitShown ? <span className={styles.unit}>&nbsp;{copy.amountUnit}</span> : null}
        </p>
        {result.limit_excluded ? <p className={styles.caption}>{copy.ledgerLimitExcludedSentence}</p> : null}
      </div>
    </section>
  );
}
