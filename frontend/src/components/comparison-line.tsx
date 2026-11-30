import type { ProfileField } from "../lib/api-types";
import { copyFor, labelField, labelOf } from "../lib/copy";
import { formatAmount } from "../lib/format";
import type { Language } from "../lib/language";
import styles from "./comparison-line.module.css";

// A comparison line: a profile field that is not editable and is the base field of a cross-field rule, shown with
// all its served digits, its label in the page language and the caption "chỉ để đối chiếu" (English: "for comparison
// only").
export function ComparisonLine({
  field,
  fieldIndex,
  mark,
  language,
}: {
  field: ProfileField;
  fieldIndex: number;
  mark: boolean;
  language: Language;
}) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  return (
    <p className={styles.line}>
      <span className={styles.label}>
        <span {...at(`result.fields.${fieldIndex}.${labelField(language)}`)}>{labelOf(field, language)}</span>{" "}
        <span className={styles.caption}>({copyFor(language).comparisonCaption})</span>
      </span>
      <span className={styles.value} {...at(`result.fields.${fieldIndex}.value`)}>{formatAmount(field.value, language)}</span>
    </p>
  );
}
