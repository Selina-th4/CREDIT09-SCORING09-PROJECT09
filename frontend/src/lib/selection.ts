import type { EditablePoints, ReasonCode } from "./api-types";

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
