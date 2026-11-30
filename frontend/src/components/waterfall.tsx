import type { CSSProperties } from "react";

import type { AssessmentResult } from "../lib/api-types";
import { copyFor, labelField, labelOf } from "../lib/copy";
import { formatPoints, formatScore, formatSignedPoints } from "../lib/format";
import type { Language } from "../lib/language";
import { type BarPlacement, waterfallPlacement } from "../lib/placement";
import { waterfallEditableRows } from "../lib/selection";
import { SimulatedBadge } from "./simulated-badge";
import styles from "./waterfall.module.css";

export const WATERFALL_HEADING_ID = "bieu-do-thac-nuoc";

interface Row {
  readonly key: string;
  readonly label: string;
  readonly labelPath: string | null;
  readonly value: string;
  readonly valuePath: string;
  readonly points: number;
}

function Bar({ placement }: { placement: BarPlacement | null | undefined }) {
  return (
    <span className={styles.track} aria-hidden="true">
      {placement === null || placement === undefined ? null : (
        <span className={`${styles.bar} ${styles[placement.tone]}`} style={placement.style as CSSProperties} />
      )}
    </span>
  );
}

// The waterfall in score points: the start, each reason in API order, each editable field that is not a reason and
// has points, the other factors when served, and the sum row that prints the served score. Bars are placed by the
// placement module; the axis has grid lines and no tick number; every value is printed in its own row, in the page
// language.
export function Waterfall({ result, mark, language }: { result: AssessmentResult; mark: boolean; language: Language }) {
  const copy = copyFor(language);
  const at = (path: string | null) => (mark && path !== null ? { "data-api-path": path } : {});
  const decimals = result.decimals;
  const labelKey = labelField(language);
  const reasonRows: Row[] = result.reason_codes.map((reason, index) => ({
    key: `reason-${index}`,
    label: labelOf(reason, language),
    labelPath: `result.reason_codes.${index}.${labelKey}`,
    value: formatSignedPoints({ units: reason.points, decimals }, language),
    valuePath: `result.reason_codes.${index}.points`,
    points: reason.points,
  }));
  const editableRows: Row[] = waterfallEditableRows(result.reason_codes, result.editable_points).map((row) => ({
    key: `editable-${row.index}`,
    label: labelOf(row.entry, language),
    labelPath: `result.editable_points.${row.index}.${labelKey}`,
    value: formatPoints({ units: row.entry.points, decimals }, language),
    valuePath: `result.editable_points.${row.index}.points`,
    points: row.entry.points,
  }));
  const otherRows: Row[] = result.other_points === null ? [] : [{
    key: "others",
    label: copy.waterfallOthersRow,
    labelPath: null,
    value: formatPoints({ units: result.other_points, decimals }, language),
    valuePath: "result.other_points",
    points: result.other_points,
  }];
  const rows = [...reasonRows, ...editableRows, ...otherRows];
  const placed = waterfallPlacement({
    start: result.start_points,
    bars: rows.map((row) => row.points),
    clipped: result.clipped,
  });

  return (
    <div className={styles.waterfall}>
      <h3 id={WATERFALL_HEADING_ID} className={styles.heading}>{copy.waterfallHeading}</h3>
      <p className={styles.hint}>{copy.waterfallHint}</p>
      <ol className={styles.rows} aria-labelledby={WATERFALL_HEADING_ID}>
        <li className={styles.row}>
          <span className={styles.label}>{copy.waterfallStartRow}</span>
          <Bar placement={placed.start} />
          <span className={styles.value} {...at("result.start_points")}>
            {formatPoints({ units: result.start_points, decimals }, language)}
          </span>
        </li>
        {rows.map((row, index) => (
          <li key={row.key} className={styles.row}>
            <span className={styles.label} {...at(row.labelPath)}>{row.label}</span>
            <Bar placement={placed.bars[index]} />
            <span className={styles.value} {...at(row.valuePath)}>{row.value}</span>
          </li>
        ))}
        <li className={`${styles.row} ${styles.sum}`}>
          <span className={styles.label}>
            {copy.waterfallTotalRow} <SimulatedBadge language={language} />
          </span>
          <Bar placement={placed.total} />
          <span className={styles.value} {...at("result.shown_score")}>
            {formatScore({ units: result.shown_score, decimals, approximate: result.approximate }, language)}
          </span>
        </li>
      </ol>
      {result.clipped ? <p className={styles.note}>{copy.waterfallClippedNote}</p> : null}
      <p className={styles.note}>{copy.waterfallNote}</p>
      <details className={styles.reading}>
        <summary className={styles.summary}>{copy.readingSummary}</summary>
        <p>{copy.readingBody}</p>
        <p>{copy.gradeReading}</p>
      </details>
    </div>
  );
}
