import type { Difference, EditableFieldRule } from "../lib/api-types";
import {
  EDITED_POINTS_HEADING,
  SENT_VALUE_LABEL,
  TABLE_HEAD_BASE,
  TABLE_HEAD_CHANGE,
  TABLE_HEAD_SCENARIO,
} from "../lib/copy";
import { formatNumber, formatOptionalPoints, formatOptionalSignedPoints } from "../lib/format";
import styles from "./edited-points-table.module.css";

// The value sent for a field, shown back: a number formatted, a text as typed.
function sentText(value: unknown): string {
  if (typeof value === "number") {
    return formatNumber(value);
  }
  return typeof value === "string" ? value : formatNumber(null);
}

// The points of each edited field (base, scenario, change), rows in the order of `editable_fields`, with the value
// that was sent for it.
export function EditedPointsTable({
  difference,
  fields,
  sent,
  mark,
}: {
  difference: Difference;
  fields: readonly EditableFieldRule[];
  sent: Readonly<Record<string, unknown>>;
  mark: boolean;
}) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const decimals = difference.base.decimals;
  const points = difference.edited_field_points;
  return (
    <table className={styles.table}>
      <thead>
        <tr>
          <th scope="col">{EDITED_POINTS_HEADING}</th>
          <th scope="col">{SENT_VALUE_LABEL}</th>
          <th scope="col">{TABLE_HEAD_BASE}</th>
          <th scope="col">{TABLE_HEAD_SCENARIO}</th>
          <th scope="col">{TABLE_HEAD_CHANGE}</th>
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
              <th scope="row">{field.label_vi_short}</th>
              <td>{sentText(sent[field.name])}</td>
              <td><span {...at(`${path}.base`)}>{formatOptionalPoints({ units: row.base, decimals })}</span></td>
              <td><span {...at(`${path}.scenario`)}>{formatOptionalPoints({ units: row.scenario, decimals })}</span></td>
              <td><span {...at(`${path}.change`)}>{formatOptionalSignedPoints({ units: row.change, decimals })}</span></td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
