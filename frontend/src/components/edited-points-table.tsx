import type { Difference, EditableFieldRule } from "../lib/api-types";
import { copyFor, labelOf } from "../lib/copy";
import { formatAmount, formatNumber, formatOptionalSignedPoints } from "../lib/format";
import type { Language } from "../lib/language";
import styles from "./edited-points-table.module.css";

// The value sent for a field, shown back: a number as an amount in the page language (the editable fields are
// amounts), a text as typed.
function sentText(value: unknown, language: Language): string {
  if (typeof value === "number") {
    return formatAmount(value, language);
  }
  return typeof value === "string" ? value : formatNumber(null, language);
}

// The points of each edited field (base, scenario, change), each a contribution signed as in the waterfall, rows in
// the order of `editable_fields`, with the value that was sent for it. A run that edits no field has no table. The table roles are written out, so a phone layout
// that changes how the rows are drawn keeps them for screen readers.
export function EditedPointsTable({
  difference,
  fields,
  sent,
  mark,
  language,
}: {
  difference: Difference;
  fields: readonly EditableFieldRule[];
  sent: Readonly<Record<string, unknown>>;
  mark: boolean;
  language: Language;
}) {
  const copy = copyFor(language);
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const decimals = difference.base.decimals;
  const points = difference.edited_field_points;
  if (!fields.some((field) => Object.hasOwn(points, field.name))) {
    return null;
  }
  return (
    <table className={styles.table} role="table">
      <thead role="rowgroup">
        <tr role="row">
          <th scope="col" role="columnheader">{copy.editedPointsHeading}</th>
          <th scope="col" role="columnheader">{copy.sentValueLabel}</th>
          <th scope="col" role="columnheader">{copy.tableHeadBase}</th>
          <th scope="col" role="columnheader">{copy.tableHeadScenario}</th>
          <th scope="col" role="columnheader">{copy.tableHeadChange}</th>
        </tr>
      </thead>
      <tbody role="rowgroup">
        {fields.map((field) => {
          const row = Object.hasOwn(points, field.name) ? points[field.name] : undefined;
          if (row === undefined) {
            return null;
          }
          const path = `result.difference.edited_field_points.${field.name}`;
          return (
            <tr key={field.name} role="row">
              <th scope="row" role="rowheader">{labelOf(field, language)}</th>
              <td role="cell">{sentText(Object.hasOwn(sent, field.name) ? sent[field.name] : undefined, language)}</td>
              <td role="cell"><span {...at(`${path}.base`)}>{formatOptionalSignedPoints({ units: row.base, decimals }, language)}</span></td>
              <td role="cell"><span {...at(`${path}.scenario`)}>{formatOptionalSignedPoints({ units: row.scenario, decimals }, language)}</span></td>
              <td role="cell"><span {...at(`${path}.change`)}>{formatOptionalSignedPoints({ units: row.change, decimals }, language)}</span></td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
