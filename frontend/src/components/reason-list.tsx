import type { Direction, ReasonCode } from "../lib/api-types";
import { copyFor, labelField, labelOf } from "../lib/copy";
import { formatSignedPoints } from "../lib/format";
import type { Language } from "../lib/language";
import styles from "./reason-list.module.css";

type Marker = "raises" | "lowers" | "none";

// `direction` mapped to a marker class; a value outside the three gives no marker and no words.
const MARKERS: Readonly<Record<Direction, Marker>> = {
  "raises risk": "raises",
  "lowers risk": "lowers",
  "no effect": "none",
};

export const REASONS_HEADING_ID = "ly-do-chinh";

// The reasons in the API's order: direction words and marker, the label of the page language (Vietnamese: the short
// label with the full label under it; English: the English label alone), and the signed points.
export function ReasonList({
  reasons,
  decimals,
  mark,
  language,
}: {
  reasons: readonly ReasonCode[];
  decimals: number;
  mark: boolean;
  language: Language;
}) {
  const copy = copyFor(language);
  const words: Readonly<Record<Marker, string>> = {
    raises: copy.directionRaisesRisk,
    lowers: copy.directionLowersRisk,
    none: copy.directionNoEffect,
  };
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  return (
    <div className={styles.reasons}>
      <h3 id={REASONS_HEADING_ID} className={styles.heading}>{copy.reasonsHeading}</h3>
      <ol className={styles.list} aria-labelledby={REASONS_HEADING_ID}>
        {reasons.map((reason, index) => {
          const marker = Object.hasOwn(MARKERS, reason.direction) ? MARKERS[reason.direction] : undefined;
          return (
            <li key={`${index}`} className={styles.row}>
              {marker === undefined ? <span /> : (
                <span className={`${styles.marker} ${styles[marker]}`} aria-hidden="true" />
              )}
              <span className={styles.text}>
                {marker === undefined ? null : (
                  <span className={`${styles.words} ${styles[`${marker}Words`]}`}>{words[marker]}</span>
                )}
                <span className={styles.label} {...at(`result.reason_codes.${index}.${labelField(language)}`)}>
                  {labelOf(reason, language)}
                </span>
                {language === "vi" ? <span className={styles.full}>{reason.label_vi}</span> : null}
              </span>
              <span className={styles.points} {...at(`result.reason_codes.${index}.points`)}>
                {formatSignedPoints({ units: reason.points, decimals }, language)}
              </span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
