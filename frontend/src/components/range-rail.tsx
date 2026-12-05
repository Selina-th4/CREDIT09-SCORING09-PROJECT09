import type { CSSProperties } from "react";

import type { Range } from "../lib/api-types";
import { copyFor } from "../lib/copy";
import type { Language } from "../lib/language";
import { railPlacement } from "../lib/placement";
import styles from "./range-rail.module.css";

// The range rail of one field: the accepted range as the track, the common range shaded, markers for the base value
// and the typed value. Decorative (hidden from screen readers); the ranges are written in the range text.
export function RangeRail({
  hard,
  warning,
  base,
  typed,
  language,
}: {
  hard: Range;
  warning: Range;
  base: number | null;
  typed: number | null;
  language: Language;
}) {
  const copy = copyFor(language);
  const placed = railPlacement({
    hardLow: hard.low,
    hardHigh: hard.high,
    warningLow: warning.low,
    warningHigh: warning.high,
    base,
    typed,
  });
  return (
    <div className={styles.rail} aria-hidden="true">
      <span className={styles.track} />
      <span className={styles.common} style={placed.warning as unknown as CSSProperties} />
      {placed.base === null ? null : (
        <span className={`${styles.marker} ${styles.base}`} style={placed.base as unknown as CSSProperties}>
          <span className={styles.word}>{copy.railBaseMark}</span>
        </span>
      )}
      {placed.typed === null ? null : (
        <span className={`${styles.marker} ${styles.typed}`} style={placed.typed as unknown as CSSProperties}>
          <span className={styles.word}>{copy.railTypedMark}</span>
        </span>
      )}
    </div>
  );
}
