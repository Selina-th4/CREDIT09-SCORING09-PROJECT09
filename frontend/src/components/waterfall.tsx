import type { CSSProperties } from "react";

import type { AssessmentResult } from "../lib/api-types";
import {
  GRADE_READING,
  READING_BODY,
  READING_SUMMARY,
  WATERFALL_CLIPPED_NOTE,
  WATERFALL_HEADING,
  WATERFALL_HINT,
  WATERFALL_NOTE,
  WATERFALL_OTHERS_ROW,
  WATERFALL_START_ROW,
  WATERFALL_TOTAL_ROW,
} from "../lib/copy";
import { formatPoints, formatScore, formatSignedPoints } from "../lib/format";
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
// placement module; the axis has grid lines and no tick number; every value is printed in its own row.
export function Waterfall({ result, mark }: { result: AssessmentResult; mark: boolean }) {
  const at = (path: string | null) => (mark && path !== null ? { "data-api-path": path } : {});
  const decimals = result.decimals;
  const reasonRows: Row[] = result.reason_codes.map((reason, index) => ({
    key: `reason-${index}`,
    label: reason.label_vi_short,
    labelPath: `result.reason_codes.${index}.label_vi_short`,
    value: formatSignedPoints({ units: reason.points, decimals }),
    valuePath: `result.reason_codes.${index}.points`,
    points: reason.points,
  }));
  const editableRows: Row[] = waterfallEditableRows(result.reason_codes, result.editable_points).map((row) => ({
    key: `editable-${row.index}`,
    label: row.entry.label_vi_short,
    labelPath: `result.editable_points.${row.index}.label_vi_short`,
    value: formatPoints({ units: row.entry.points, decimals }),
    valuePath: `result.editable_points.${row.index}.points`,
    points: row.entry.points,
  }));
  const otherRows: Row[] = result.other_points === null ? [] : [{
    key: "others",
    label: WATERFALL_OTHERS_ROW,
    labelPath: null,
    value: formatPoints({ units: result.other_points, decimals }),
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
      <h3 id={WATERFALL_HEADING_ID} className={styles.heading}>{WATERFALL_HEADING}</h3>
      <p className={styles.hint}>{WATERFALL_HINT}</p>
      <ol className={styles.rows} aria-labelledby={WATERFALL_HEADING_ID}>
        <li className={styles.row}>
          <span className={styles.label}>{WATERFALL_START_ROW}</span>
          <Bar placement={placed.start} />
          <span className={styles.value} {...at("result.start_points")}>
            {formatPoints({ units: result.start_points, decimals })}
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
            {WATERFALL_TOTAL_ROW} <SimulatedBadge />
          </span>
          <Bar placement={placed.total} />
          <span className={styles.value} {...at("result.shown_score")}>
            {formatScore({ units: result.shown_score, decimals, approximate: result.approximate })}
          </span>
        </li>
      </ol>
      {result.clipped ? <p className={styles.note}>{WATERFALL_CLIPPED_NOTE}</p> : null}
      <p className={styles.note}>{WATERFALL_NOTE}</p>
      <details className={styles.reading}>
        <summary className={styles.summary}>{READING_SUMMARY}</summary>
        <p>{READING_BODY}</p>
        <p>{GRADE_READING}</p>
      </details>
    </div>
  );
}
