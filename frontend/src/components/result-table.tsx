import type { Difference, SideSummary } from "../lib/api-types";
import { copyFor, gradeNameOf, ownSentence } from "../lib/copy";
import { formatAmount, formatNumberChange, formatScore, formatScoreChange } from "../lib/format";
import type { Language } from "../lib/language";
import styles from "./result-table.module.css";
import { SimulatedBadge } from "./simulated-badge";

type SideName = "base" | "scenario";

// The before/after table of a What-if result: score, grade and limit of each side and their change, every value a
// served field formatted by the formatting module in the page language; "≈", the clipped sentence and the limit
// sentence per side.
export function ResultTable({ difference, mark, language }: { difference: Difference; mark: boolean; language: Language }) {
  const copy = copyFor(language);
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const decimals = difference.base.decimals;

  const scoreCell = (side: SideName, summary: SideSummary) => (
    <td>
      <span {...at(`result.difference.${side}.shown_score`)}>
        {formatScore({ units: summary.shown_score, decimals: summary.decimals, approximate: summary.approximate }, language)}
      </span>
      {summary.clipped ? <span className={styles.note}>{ownSentence("score-clipped", {}, side, language)}</span> : null}
    </td>
  );
  const gradeCell = (side: SideName, summary: SideSummary) => {
    const name = gradeNameOf(summary.grade_info, language);
    return (
      <td>
        {name === null ? null : (
          <>
            <span {...(language === "vi" ? at(`result.difference.${side}.grade_info.name_vi`) : {})}>{name}</span>{" "}
          </>
        )}
        <span className={styles.code} {...at(`result.difference.${side}.grade_info.code`)}>{summary.grade_info.code}</span>
      </td>
    );
  };
  const limitCell = (side: SideName, summary: SideSummary) => (
    <td>
      <span {...at(`result.difference.${side}.limit`)}>
        {summary.limit_excluded ? formatAmount(null, language) : formatAmount(summary.limit, language)}
      </span>
      {summary.limit_excluded ? <span className={styles.note}>{copy.ledgerLimitExcludedSentence}</span> : null}
    </td>
  );
  const limitChange = difference.limit_change === null
    ? formatNumberChange(null, language)
    : `${formatNumberChange(difference.limit_change, language)} ${copy.amountUnit}`;

  return (
    <table className={styles.table}>
      <thead>
        <tr>
          <th scope="col">{copy.tableHeadItem}</th>
          <th scope="col">{copy.tableHeadBase}</th>
          <th scope="col">{copy.tableHeadScenario}</th>
          <th scope="col">{copy.tableHeadChange}</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <th scope="row">
            {copy.scoreLabel} <SimulatedBadge language={language} />
          </th>
          {scoreCell("base", difference.base)}
          {scoreCell("scenario", difference.scenario)}
          <td>
            <span {...at("result.difference.shown_score_change")}>
              {formatScoreChange({ units: difference.shown_score_change, decimals }, language)}
            </span>
          </td>
        </tr>
        <tr>
          <th scope="row">{copy.gradeLabel}</th>
          {gradeCell("base", difference.base)}
          {gradeCell("scenario", difference.scenario)}
          <td>{difference.grade_changed ? copy.gradeChanged : copy.gradeUnchanged}</td>
        </tr>
        <tr>
          <th scope="row">
            {copy.limitLabel} <SimulatedBadge language={language} />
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
