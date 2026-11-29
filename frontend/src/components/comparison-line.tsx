import type { ProfileField } from "../lib/api-types";
import { COMPARISON_CAPTION } from "../lib/copy";
import { formatAmount } from "../lib/format";
import styles from "./comparison-line.module.css";

// A comparison line: a profile field that is not editable and is the base field of a cross-field rule, shown with
// all its served digits and the caption "chỉ để đối chiếu".
export function ComparisonLine({ field, fieldIndex, mark }: { field: ProfileField; fieldIndex: number; mark: boolean }) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  return (
    <p className={styles.line}>
      <span className={styles.label}>
        <span {...at(`result.fields.${fieldIndex}.label_vi_short`)}>{field.label_vi_short}</span>{" "}
        <span className={styles.caption}>({COMPARISON_CAPTION})</span>
      </span>
      <span className={styles.value} {...at(`result.fields.${fieldIndex}.value`)}>{formatAmount(field.value)}</span>
    </p>
  );
}
