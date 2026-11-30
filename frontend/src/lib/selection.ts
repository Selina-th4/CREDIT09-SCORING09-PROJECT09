import type {
  CodeRecord,
  CrossFieldRule,
  EditableFieldRule,
  EditablePoints,
  ProfileField,
  ReasonCode,
  WhatIfEdit,
} from "./api-types";
import { readTypedValue, type TypedValue } from "./input-grammar";
import type { Language } from "./language";

// Display selections: which served entries a screen shows, in the API's order. Nothing is computed, sorted or
// reordered here; each refused construct of the static boundary check has its line in t2-allow-list.txt.

export interface WaterfallEditableRow {
  // The position of the entry in `editable_points`, which names its API path.
  readonly index: number;
  readonly entry: EditablePoints & { readonly points: number };
}

// The editable-field rows of the waterfall: an entry whose field is also a reason's feature is not repeated, and an
// entry with empty points has no row (UI/UX contract section 6; protocol section 4 rule 1).
export function waterfallEditableRows(
  reasons: readonly ReasonCode[],
  editable: readonly EditablePoints[],
): readonly WaterfallEditableRow[] {
  return editable.map((entry, index) => ({ entry, index })).filter((row): row is WaterfallEditableRow => row.entry.points !== null && !reasons.some((reason) => reason.feature === row.entry.field));
}

interface ReadField {
  readonly field: string;
  readonly read: TypedValue;
}

interface TypedField {
  readonly field: string;
  readonly read: Exclude<TypedValue, { kind: "empty" }>;
}

function isTyped(entry: ReadField): entry is TypedField {
  return entry.read.kind !== "empty";
}

// The request body of a run: only the inputs the officer typed in, in the order of `editable_fields`, each value as
// the input grammar reads it (a number inside the grammar, the typed text otherwise). Nothing typed gives an empty
// list. No type, sign, range or field check (protocol section 4 rule 3). The grammar is that of the page language.
export function requestEdits(
  fields: readonly EditableFieldRule[],
  typed: Readonly<Record<string, string>>,
  language: Language = "vi",
): WhatIfEdit[] {
  const entries: ReadField[] = fields.map((field) => ({ field: field.name, read: readTypedValue(typed[field.name] ?? "", language) }));
  const typedOnly = entries.filter(isTyped);
  return typedOnly.map((entry) => ({ field: entry.field, value: entry.read.value }));
}

// A code record with its position in the API's list.
export interface IndexedRecord {
  readonly index: number;
  readonly record: CodeRecord;
}

// The refusals and warnings shown under one input: those whose field is that input's field, in API order.
export function recordsUnderField(records: readonly IndexedRecord[], fieldName: string): readonly IndexedRecord[] {
  return records.filter((item) => item.record.field === fieldName);
}

// The refusals and warnings shown in the notice: those whose field is no editable field, in API order.
export function recordsInNotice(records: readonly IndexedRecord[], editableNames: readonly string[]): readonly IndexedRecord[] {
  return records.filter((item) => item.record.field === null || !editableNames.includes(item.record.field));
}

// The comparison lines: each profile field that is not editable and is the base field of a cross-field rule, in the
// order of the profile's fields (UI/UX contract sections 5 and 6, decision R90-2).
export function comparisonFields(fields: readonly ProfileField[], rules: readonly CrossFieldRule[]): readonly ProfileField[] {
  return fields.filter((field) => !field.editable && rules.some((rule) => rule.base_field === field.name));
}

// A message of the notice with its sentence.
export interface NoticeLine {
  readonly index: number;
  readonly sentence: string;
}

// The system-fault sentence is shown once, in the place of its first code; every other sentence stays in API order.
export function systemFaultOnce(lines: readonly NoticeLine[], systemFault: string): readonly NoticeLine[] {
  return lines.filter((line, position) => line.sentence !== systemFault || lines.findIndex((other) => other.sentence === systemFault) === position);
}
