// Types of the API bodies, written from the API contract (envelope, request and payloads).
// Points and the shown score are integer counts of units of 10^-decimals; every other number is served as held.

export type EnvelopeStatus = "ready" | "not-ready" | "evaluated" | "refused" | "error";

export type Side = "base" | "scenario";

export interface CodeRecord {
  code: string;
  field: string | null;
  side: Side | null;
}

export interface Envelope<TResult> {
  api_version: "v1";
  simulated: true;
  statement?: string;
  status: EnvelopeStatus;
  refusals: CodeRecord[];
  warnings: CodeRecord[];
  result: TResult | null;
}

export type LabelMark = "official" | "derived";

export interface Labels {
  label_en: string;
  label_mark: LabelMark;
  label_vi: string;
  label_vi_short: string;
}

export interface ApplicationSummary {
  id: string;
  display_name: string;
  synthetic: boolean;
}

export interface ApplicationsResult {
  applications: ApplicationSummary[];
}

export interface ProfileField extends Labels {
  name: string;
  value: number | null;
  editable: boolean;
}

export interface ApplicationResult extends ApplicationSummary {
  fields: ProfileField[];
}

export interface GradeInfo {
  code: string;
  name_vi: string;
  rank: number;
  count: number;
}

export type Direction = "raises risk" | "lowers risk" | "no effect";

export interface ReasonCode extends Labels {
  feature: string;
  direction: Direction;
  points: number;
}

export interface SideSummary {
  score: number;
  shown_score: number;
  decimals: number;
  clipped: boolean;
  approximate: boolean;
  grade: string;
  grade_info: GradeInfo;
  limit: number | null;
  limit_excluded: boolean;
  reason_codes: ReasonCode[];
}

export interface EditablePoints extends Labels {
  field: string;
  points: number | null;
}

export interface AssessmentResult extends SideSummary {
  start_points: number;
  other_points: number | null;
  editable_points: EditablePoints[];
}

export interface EditedFieldPoints {
  base: number | null;
  scenario: number | null;
  change: number | null;
}

export interface Difference {
  simulated: true;
  statement: string;
  base: SideSummary;
  scenario: SideSummary;
  score_change: number;
  shown_score_change: number;
  grade_changed: boolean;
  limit_change: number | null;
  reason_codes: { added: string[]; removed: string[]; kept: string[] };
  edited_field_points: Record<string, EditedFieldPoints>;
}

export interface WhatIfResult {
  status: "evaluated" | "refused";
  refusals: CodeRecord[];
  warnings: CodeRecord[];
  difference: Difference | null;
}

export interface WhatIfEdit {
  field: string;
  value: unknown;
}

export interface WhatIfRequest {
  edits: WhatIfEdit[];
}

export interface Range {
  low: number;
  high: number;
}

export interface RangeCode {
  code: string;
  ends: { low?: number; high?: number };
}

export interface EditableFieldRule extends Labels {
  name: string;
  rule: { integer: boolean; sign: string };
  hard_range: Range;
  warning_range: Range;
  levels: unknown[] | null;
  range_codes: RangeCode[];
}

export interface CrossFieldRule {
  name: string;
  code: string;
  edited_field: string;
  base_field: string;
}

export interface NeverEditable {
  class: string;
  code: string;
}

export interface RulesResult {
  editable_fields: EditableFieldRule[];
  cross_field_rules: CrossFieldRule[];
  never_editable: NeverEditable[];
}

export interface CodeEntry {
  code: string;
  class: string;
  http_status: number | null;
  side: string;
  test: string;
  message_key: string;
}

export interface CodesResult {
  codes: CodeEntry[];
}
