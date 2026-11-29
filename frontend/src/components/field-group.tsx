"use client";

import type { EditableFieldRule, ProfileField } from "../lib/api-types";
import { BASE_VALUE_LABEL, BASE_VALUE_MISSING, HARD_RANGE_LABEL, WARNING_RANGE_LABEL } from "../lib/copy";
import { formatAmount, formatNumber } from "../lib/format";
import { readTypedValue } from "../lib/input-grammar";
import styles from "./field-group.module.css";
import { RangeRail } from "./range-rail";

export interface FieldMessage {
  // The position of the code in the API's list.
  readonly index: number;
  readonly sentence: string;
  readonly kind: "refusal" | "warning";
}

// One What-if field group: the label, the base value, an empty input, the range rail, the range text and the
// messages placed under it. The typed text is never checked here; the API answers.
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
}) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const read = readTypedValue(typed);
  const base = field === undefined ? null : field.value;
  const refused = messages.some((message) => message.kind === "refusal");
  const warned = messages.some((message) => message.kind === "warning");
  const rangeId = `${inputId}-khoang`;
  const describedBy = [rangeId, ...messages.map((message) => `${inputId}-thong-bao-${message.index}`)].join(" ");
  const basePath = fieldIndex === -1 ? null : `result.fields.${fieldIndex}.value`;
  const rangePath = `result.editable_fields.${ruleIndex}`;
  const readOnly = rule.levels !== null;

  return (
    <div className={`${styles.group} ${refused ? styles.refused : ""} ${warned ? styles.warned : ""}`}>
      <label className={styles.label} htmlFor={inputId}>{rule.label_vi_short}</label>
      <p className={styles.full}>{rule.label_vi}</p>
      <div className={styles.row}>
        <div className={styles.base}>
          <span className={styles.baseLabel}>{BASE_VALUE_LABEL}</span>
          <span className={styles.baseValue} {...(basePath === null ? {} : at(basePath))}>
            {base === null ? BASE_VALUE_MISSING : formatAmount(base)}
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
      />
      <p id={rangeId} className={styles.range}>
        {WARNING_RANGE_LABEL}: <span {...at(`${rangePath}.warning_range.low`)}>{formatNumber(rule.warning_range.low)}</span>
        {" – "}
        <span {...at(`${rangePath}.warning_range.high`)}>{formatNumber(rule.warning_range.high)}</span>
        {" · "}
        {HARD_RANGE_LABEL}: <span {...at(`${rangePath}.hard_range.low`)}>{formatNumber(rule.hard_range.low)}</span>
        {" – "}
        <span {...at(`${rangePath}.hard_range.high`)}>{formatNumber(rule.hard_range.high)}</span>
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
