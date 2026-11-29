import type { Difference, SideSummary } from "../lib/api-types";
import {
  AMOUNT_UNIT,
  GRADE_CHANGED,
  GRADE_LABEL,
  GRADE_UNCHANGED,
  LEDGER_LIMIT_EXCLUDED_SENTENCE,
  LIMIT_LABEL,
  OWN_SENTENCES,
  SCORE_LABEL,
  TABLE_HEAD_BASE,
  TABLE_HEAD_CHANGE,
  TABLE_HEAD_ITEM,
  TABLE_HEAD_SCENARIO,
} from "../lib/copy";
import { formatAmount, formatNumberChange, formatScore, formatScoreChange } from "../lib/format";
import styles from "./result-table.module.css";
import { SimulatedBadge } from "./simulated-badge";

type SideName = "base" | "scenario";

// The before/after table of a What-if result: score, grade and limit of each side and their change, every value a
// served field formatted by the formatting module; "≈", the clipped sentence and the limit sentence per side.
export function ResultTable({ difference, mark }: { difference: Difference; mark: boolean }) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const decimals = difference.base.decimals;

  const scoreCell = (side: SideName, summary: SideSummary) => (
    <td>
      <span {...at(`result.difference.${side}.shown_score`)}>
        {formatScore({ units: summary.shown_score, decimals: summary.decimals, approximate: summary.approximate })}
      </span>
      {summary.clipped ? <span className={styles.note}>{OWN_SENTENCES["score-clipped"]?.({}, side)}</span> : null}
    </td>
  );
  const gradeCell = (side: SideName, summary: SideSummary) => (
    <td>
      <span {...at(`result.difference.${side}.grade_info.name_vi`)}>{summary.grade_info.name_vi}</span>{" "}
      <span className={styles.code} {...at(`result.difference.${side}.grade_info.code`)}>{summary.grade_info.code}</span>
    </td>
  );
  const limitCell = (side: SideName, summary: SideSummary) => (
    <td>
      <span {...at(`result.difference.${side}.limit`)}>
        {summary.limit_excluded ? formatAmount(null) : formatAmount(summary.limit)}
      </span>
      {summary.limit_excluded ? <span className={styles.note}>{LEDGER_LIMIT_EXCLUDED_SENTENCE}</span> : null}
    </td>
  );
  const limitChange = difference.limit_change === null
    ? formatNumberChange(null)
    : `${formatNumberChange(difference.limit_change)} ${AMOUNT_UNIT}`;

  return (
    <table className={styles.table}>
      <thead>
        <tr>
          <th scope="col">{TABLE_HEAD_ITEM}</th>
          <th scope="col">{TABLE_HEAD_BASE}</th>
          <th scope="col">{TABLE_HEAD_SCENARIO}</th>
          <th scope="col">{TABLE_HEAD_CHANGE}</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">
            {SCORE_LABEL} <SimulatedBadge />
          </th>
          {scoreCell("base", difference.base)}
          {scoreCell("scenario", difference.scenario)}
          <td>
            <span {...at("result.difference.shown_score_change")}>
              {formatScoreChange({ units: difference.shown_score_change, decimals })}
            </span>
          </td>
        </tr>
        <tr>
          <th scope="row">{GRADE_LABEL}</th>
          {gradeCell("base", difference.base)}
          {gradeCell("scenario", difference.scenario)}
          <td>{difference.grade_changed ? GRADE_CHANGED : GRADE_UNCHANGED}</td>
        </tr>
        <tr>
          <th scope="row">
            {LIMIT_LABEL} <SimulatedBadge />
          </th>
          {limitCell("base", difference.base)}
          {limitCell("scenario", difference.scenario)}
          <td>
            <span {...at("result.difference.limit_change")}>{limitChange}</span>
          </td>
        </tr>
      </tbody>
    </table>
  );
}
