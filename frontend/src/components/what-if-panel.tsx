"use client";

import { type FormEvent, useEffect, useRef, useState } from "react";

import type { CodeEntry, CodeRecord, Envelope, ProfileField, RulesResult, WhatIfResult } from "../lib/api-types";
import { copyFor, labelOf, ownSentence, type SentenceValues, sentenceFor } from "../lib/copy";
import { checkEnvelope } from "../lib/envelope";
import { formatNumber } from "../lib/format";
import type { Language } from "../lib/language";
import {
  comparisonFields,
  type IndexedRecord,
  recordsInNotice,
  recordsUnderField,
  requestEdits,
  systemFaultOnce,
  typedTextOf,
} from "../lib/selection";
import { type Outcome, type ScreenState, stateOf } from "../lib/state";
import { ComparisonLine } from "./comparison-line";
import { EditedPointsTable } from "./edited-points-table";
import { FieldGroup, type FieldMessage } from "./field-group";
import { Notice } from "./notice";
import { ReasonChips } from "./reason-chips";
import { ResultTable } from "./result-table";
import { RunButton } from "./run-button";
import { Statement } from "./statement";
import styles from "./what-if-panel.module.css";

const NOTICE_ID = "kich-ban-thong-bao";
const RESULT_HEADING_ID = "ket-qua-kich-ban";
const EVALUATED: readonly ScreenState[] = ["ST-9", "ST-10", "ST-11"];

interface Run {
  readonly state: ScreenState;
  readonly envelope: Envelope<unknown> | null;
  readonly sent: Readonly<Record<string, unknown>>;
}

// The answer of the proxy route, read as the outcome of one upstream call; anything else counts as unreachable.
function outcomeOf(answer: unknown): Outcome {
  if (typeof answer === "object" && answer !== null) {
    const fields = answer as Record<string, unknown>;
    const httpStatus = fields["httpStatus"];
    if (fields["outcome"] === "response" && typeof httpStatus === "number") {
      return { kind: "response", httpStatus, check: checkEnvelope(fields["body"]) };
    }
    if (fields["outcome"] === "identifier-rejected") {
      return { kind: "identifier-rejected" };
    }
    if (fields["outcome"] === "misconfigured") {
      return { kind: "misconfigured" };
    }
  }
  return { kind: "unreachable" };
}

// S3, the What-if panel: one field group per editable field, the comparison lines, the run, the messages placed under
// their fields or in the notice, and the result, all in the page language. It posts only to the proxy route of this profile and
// checks no typed value; typed values are read by the grammar of the page language.
export function WhatIfPanel({
  id,
  rules,
  fields,
  codes,
  mark,
  language,
}: {
  id: string;
  rules: RulesResult;
  fields: readonly ProfileField[];
  codes: readonly CodeEntry[];
  mark: boolean;
  language: Language;
}) {
  const copy = copyFor(language);
  const [typed, setTyped] = useState<Readonly<Record<string, string>>>({});
  const [pending, setPending] = useState(false);
  const [run, setRun] = useState<Run | null>(null);
  const sending = useRef(false);
  const resultHeading = useRef<HTMLHeadingElement>(null);

  const classOf = (code: string): string | undefined => codes.find((entry) => entry.code === code)?.class;
  const crossCodes = rules.cross_field_rules.map((rule) => rule.code);
  const editableNames = rules.editable_fields.map((rule) => rule.name);

  useEffect(() => {
    if (run === null) {
      return;
    }
    if (EVALUATED.includes(run.state)) {
      resultHeading.current?.focus();
    } else {
      document.getElementById(NOTICE_ID)?.focus();
    }
  }, [run]);

  const submit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
    event.preventDefault();
    if (sending.current) {
      return;
    }
    sending.current = true;
    setPending(true);
    const edits = requestEdits(rules.editable_fields, typed, language);
    let answer: unknown = null;
    try {
      const response = await fetch(`/api/ho-so/${encodeURIComponent(id)}/kich-ban`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ edits }),
        cache: "no-store",
      });
      answer = await response.json();
    } catch {
      answer = null;
    }
    const outcome = outcomeOf(answer);
    const state = stateOf({ endpoint: "whatif", outcome, classOf });
    const envelope = outcome.kind === "response" && outcome.check.ok ? outcome.check.envelope : null;
    setRun({ state, envelope, sent: Object.fromEntries(edits.map((edit) => [edit.field, edit.value])) });
    setPending(false);
    sending.current = false;
  };

  const valuesFor = (record: CodeRecord): SentenceValues => {
    const rule = rules.editable_fields.find((entry) => entry.name === record.field);
    const profileField = fields.find((entry) => entry.name === record.field);
    const label = rule !== undefined ? labelOf(rule, language) : profileField === undefined ? undefined : labelOf(profileField, language);
    const ends = rule?.range_codes.find((entry) => entry.code === record.code)?.ends;
    const cross = rules.cross_field_rules.find((entry) => entry.code === record.code);
    const baseField = cross === undefined ? undefined : fields.find((entry) => entry.name === cross.base_field);
    const base = baseField === undefined ? undefined : labelOf(baseField, language);
    return {
      ...(label === undefined ? {} : { field: label }),
      ...(base === undefined ? {} : { base }),
      ...(ends?.low === undefined ? {} : { a: formatNumber(ends.low, language) }),
      ...(ends?.high === undefined ? {} : { b: formatNumber(ends.high, language) }),
    };
  };
  const sentenceOf = (record: CodeRecord): string =>
    sentenceFor(record, classOf(record.code), valuesFor(record), crossCodes, language);

  const refusedState = run !== null && (run.state === "ST-12" || run.state === "ST-13");
  const evaluatedState = run !== null && EVALUATED.includes(run.state);
  const records: IndexedRecord[] = run === null || run.envelope === null
    ? []
    : (refusedState ? run.envelope.refusals : run.envelope.warnings).map((record, index) => ({ index, record }));
  const kind: FieldMessage["kind"] = refusedState ? "refusal" : "warning";
  const noticeLines = systemFaultOnce(
    recordsInNotice(records, editableNames).map((item) => ({ index: item.index, sentence: sentenceOf(item.record) })),
    copy.systemFaultSentence,
  );
  const difference = evaluatedState && run.envelope !== null
    ? (run.envelope.result as WhatIfResult | null)?.difference ?? null
    : null;
  const messageMark = (index: number) => (mark ? { "data-message": `${index}` } : {});

  const failureSentence = (state: ScreenState): string => {
    if (state === "ST-5") {
      return copy.unreachableSentence;
    }
    if (state === "ST-6") {
      return copy.notReadySentence;
    }
    if (state === "ST-4") {
      return ownSentence("application-not-found", { identifier: id }, null, language) ?? copy.systemFaultSentence;
    }
    return copy.systemFaultSentence;
  };

  return (
    <form className={styles.form} onSubmit={submit} noValidate>
      {rules.editable_fields.map((rule, ruleIndex) => {
        const fieldIndex = fields.findIndex((field) => field.name === rule.name);
        const messages: FieldMessage[] = recordsUnderField(records, rule.name)
          .map((item) => ({ index: item.index, sentence: sentenceOf(item.record), kind }));
        return (
          <FieldGroup
            key={`${ruleIndex}`}
            rule={rule}
            ruleIndex={ruleIndex}
            field={fields[fieldIndex]}
            fieldIndex={fieldIndex}
            inputId={`kich-ban-truong-${ruleIndex}`}
            typed={typedTextOf(typed, rule.name)}
            onTyped={(text) => setTyped({ ...typed, [rule.name]: text })}
            messages={messages}
            mark={mark}
            language={language}
          />
        );
      })}
      {comparisonFields(fields, rules.cross_field_rules).map((field) => (
        <ComparisonLine key={field.name} field={field} fieldIndex={fields.indexOf(field)} mark={mark} language={language} />
      ))}
      <RunButton busy={pending} language={language} />

      {run === null ? null : (
        <div className={styles.messages}>
          {refusedState ? (
            <Notice kind="refusal" id={NOTICE_ID} language={language}>
              {run.state === "ST-12" ? <span className={styles.line}>{copy.refusedInputNotice}</span> : null}
              {noticeLines.map((line) => (
                <span key={`${line.index}`} className={styles.line} {...messageMark(line.index)}>{line.sentence}</span>
              ))}
            </Notice>
          ) : null}
          {evaluatedState ? noticeLines.map((line) => (
            <Notice key={`${line.index}`} kind="warning" language={language}>
              <span {...messageMark(line.index)}>{line.sentence}</span>
            </Notice>
          )) : null}
          {!refusedState && !evaluatedState ? (
            <Notice kind="refusal" id={NOTICE_ID} language={language}>{failureSentence(run.state)}</Notice>
          ) : null}
          {evaluatedState ? null : <p className={styles.empty}>{copy.noScenarioResult}</p>}
        </div>
      )}

      <div className={`${styles.result} ${pending ? styles.dim : ""} ${run?.state === "ST-11" ? styles.unchanged : ""}`}
        aria-live="polite">
        {difference === null || run === null ? null : (
          <>
            <h3 id={RESULT_HEADING_ID} ref={resultHeading} className={styles.heading} tabIndex={-1}>{copy.resultHeading}</h3>
            <ResultTable difference={difference} mark={mark} language={language} />
            <ReasonChips difference={difference} language={language} />
            <EditedPointsTable difference={difference} fields={rules.editable_fields} sent={run.sent} mark={mark}
              language={language} />
          </>
        )}
      </div>
      <Statement language={language} />
    </form>
  );
}
