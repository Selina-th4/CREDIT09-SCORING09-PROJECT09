import type { Difference, EditableFieldRule } from "../lib/api-types";
import { copyFor, labelOf } from "../lib/copy";
import { formatNumber, formatOptionalPoints, formatOptionalSignedPoints } from "../lib/format";
import type { Language } from "../lib/language";
import styles from "./edited-points-table.module.css";

// The value sent for a field, shown back: a number formatted in the page language, a text as typed.
function sentText(value: unknown, language: Language): string {
  if (typeof value === "number") {
    return formatNumber(value, language);
  }
  return typeof value === "string" ? value : formatNumber(null, language);
}

// The points of each edited field (base, scenario, change), rows in the order of `editable_fields`, with the value
// that was sent for it.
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
  return (
    <table className={styles.table}>
      <thead>
        <tr>
          <th scope="col">{copy.editedPointsHeading}</th>
          <th scope="col">{copy.sentValueLabel}</th>
          <th scope="col">{copy.tableHeadBase}</th>
          <th scope="col">{copy.tableHeadScenario}</th>
          <th scope="col">{copy.tableHeadChange}</th>
        </tr>
      </thead>
      <tbody>
        {fields.map((field) => {
          const row = Object.hasOwn(points, field.name) ? points[field.name] : undefined;
          if (row === undefined) {
            return null;
          }
          const path = `result.difference.edited_field_points.${field.name}`;
          return (
            <tr key={field.name}>
              <th scope="row">{labelOf(field, language)}</th>
              <td>{sentText(sent[field.name], language)}</td>
              <td><span {...at(`${path}.base`)}>{formatOptionalPoints({ units: row.base, decimals }, language)}</span></td>
              <td><span {...at(`${path}.scenario`)}>{formatOptionalPoints({ units: row.scenario, decimals }, language)}</span></td>
              <td><span {...at(`${path}.change`)}>{formatOptionalSignedPoints({ units: row.change, decimals }, language)}</span></td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
