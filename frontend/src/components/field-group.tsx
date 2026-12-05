"use client";

import type { EditableFieldRule, ProfileField } from "../lib/api-types";
import { copyFor, labelOf } from "../lib/copy";
import { formatAmount, formatNumber } from "../lib/format";
import { readTypedValue } from "../lib/input-grammar";
import type { Language } from "../lib/language";
import styles from "./field-group.module.css";
import { RangeRail } from "./range-rail";

export interface FieldMessage {
  // The position of the code in the API's list.
  readonly index: number;
  readonly sentence: string;
  readonly kind: "refusal" | "warning";
}

// One What-if field group: the label of the page language (Vietnamese with the full label under it), the base value,
// an empty input, the range rail, the range text and the messages placed under it. The typed text is never checked
// here; the API answers.
export function FieldGroup({
  rule,
  ruleIndex,
  field,
  fieldIndex,
  inputId,
  typed,
  onTyped,
  messages,
  mark,
  language,
}: {
  rule: EditableFieldRule;
  ruleIndex: number;
  field: ProfileField | undefined;
  fieldIndex: number;
  inputId: string;
  typed: string;
  onTyped: (text: string) => void;
  messages: readonly FieldMessage[];
  mark: boolean;
  language: Language;
}) {
  const copy = copyFor(language);
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const read = readTypedValue(typed, language);
  const base = field === undefined ? null : field.value;
  const refused = messages.some((message) => message.kind === "refusal");
  // The warned border marks only an input the officer typed in; a warning placed under an empty input keeps its
  // sentence and leaves the border as it is.
  const warned = messages.some((message) => message.kind === "warning") && typed !== "";
  const rangeId = `${inputId}-khoang`;
  const describedBy = [rangeId, ...messages.map((message) => `${inputId}-thong-bao-${message.index}`)].join(" ");
  const basePath = fieldIndex === -1 ? null : `result.fields.${fieldIndex}.value`;
  const rangePath = `result.editable_fields.${ruleIndex}`;
  const readOnly = rule.levels !== null;

  return (
    <div className={`${styles.group} ${refused ? styles.refused : ""} ${warned ? styles.warned : ""}`}>
      {readOnly
        ? <span className={styles.label}>{labelOf(rule, language)}</span>
        : <label className={styles.label} htmlFor={inputId}>{labelOf(rule, language)}</label>}
      {language === "vi" ? <p className={styles.full}>{rule.label_vi}</p> : null}
      <div className={styles.row}>
        <div className={styles.base}>
          <span className={styles.baseLabel}>{copy.baseValueLabel}</span>
          <span className={`${styles.baseValue} ${base === null ? styles.missing : ""}`}
            {...(basePath === null ? {} : at(basePath))}>
            {base === null ? copy.baseValueMissing : formatAmount(base, language)}
          </span>
        </div>
        {readOnly ? null : (
          <input
            id={inputId}
            className={styles.input}
            inputMode="decimal"
            autoComplete="off"
            value={typed}
            onChange={(event) => onTyped(event.target.value)}
            aria-invalid={refused ? true : undefined}
            aria-describedby={describedBy}
          />
        )}
      </div>
      <RangeRail
        hard={rule.hard_range}
        warning={rule.warning_range}
        base={base}
        typed={read.kind === "number" ? read.value : null}
        language={language}
      />
      <p id={rangeId} className={styles.range}>
        <span className={styles.rangePart}>
          {copy.warningRangeLabel}:{" "}
          <span className={styles.rangeValues}>
            <span {...at(`${rangePath}.warning_range.low`)}>{formatNumber(rule.warning_range.low, language)}</span>
            {" – "}
            <span {...at(`${rangePath}.warning_range.high`)}>{formatNumber(rule.warning_range.high, language)}</span>
          </span>
        </span>
        <span className={styles.rangeDot}>{" · "}</span>
        <span className={styles.rangePart}>
          {copy.hardRangeLabel}:{" "}
          <span className={styles.rangeValues}>
            <span {...at(`${rangePath}.hard_range.low`)}>{formatNumber(rule.hard_range.low, language)}</span>
            {" – "}
            <span {...at(`${rangePath}.hard_range.high`)}>{formatNumber(rule.hard_range.high, language)}</span>
          </span>
        </span>
      </p>
      {messages.map((message) => (
        <p
          key={`${message.index}`}
          id={`${inputId}-thong-bao-${message.index}`}
          className={message.kind === "refusal" ? styles.error : styles.warning}
          {...(mark ? { "data-message": `${message.index}` } : {})}
        >
          {message.sentence}
        </p>
      ))}
    </div>
  );
}
