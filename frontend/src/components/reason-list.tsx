import type { Direction, ReasonCode } from "../lib/api-types";
import {
  DIRECTION_LOWERS_RISK,
  DIRECTION_NO_EFFECT,
  DIRECTION_RAISES_RISK,
  REASONS_HEADING,
} from "../lib/copy";
import { formatSignedPoints } from "../lib/format";
import styles from "./reason-list.module.css";

// `direction` mapped to fixed words and a marker class; a value outside the three gives no marker and no words.
const DIRECTIONS: Readonly<Record<Direction, { words: string; marker: "raises" | "lowers" | "none" }>> = {
  "raises risk": { words: DIRECTION_RAISES_RISK, marker: "raises" },
  "lowers risk": { words: DIRECTION_LOWERS_RISK, marker: "lowers" },
  "no effect": { words: DIRECTION_NO_EFFECT, marker: "none" },
};

export const REASONS_HEADING_ID = "ly-do-chinh";

// The reasons in the API's order: direction words and marker, short label, full label, the official English
// label as a caption, and the signed points.
export function ReasonList({
  reasons,
  decimals,
  mark,
}: {
  reasons: readonly ReasonCode[];
  decimals: number;
  mark: boolean;
}) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  return (
    <div className={styles.reasons}>
      <h3 id={REASONS_HEADING_ID} className={styles.heading}>{REASONS_HEADING}</h3>
      <ol className={styles.list} aria-labelledby={REASONS_HEADING_ID}>
        {reasons.map((reason, index) => {
          const direction = Object.hasOwn(DIRECTIONS, reason.direction) ? DIRECTIONS[reason.direction] : undefined;
          return (
            <li key={`${index}`} className={styles.row}>
              {direction === undefined ? <span /> : (
                <span className={`${styles.marker} ${styles[direction.marker]}`} aria-hidden="true" />
              )}
              <span className={styles.text}>
                {direction === undefined ? null : (
                  <span className={`${styles.words} ${styles[`${direction.marker}Words`]}`}>{direction.words}</span>
                )}
                <span className={styles.label} {...at(`result.reason_codes.${index}.label_vi_short`)}>
                  {reason.label_vi_short}
                </span>
                <span className={styles.full}>{reason.label_vi}</span>
                {reason.label_mark === "official" ? <span className={styles.english}>{reason.label_en}</span> : null}
              </span>
              <span className={styles.points} {...at(`result.reason_codes.${index}.points`)}>
                {formatSignedPoints({ units: reason.points, decimals })}
              </span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
