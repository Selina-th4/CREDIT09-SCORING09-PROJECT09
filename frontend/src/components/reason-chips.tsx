import type { Difference, ReasonCode } from "../lib/api-types";
import { CHIP_ADDED, CHIP_KEPT, CHIP_REMOVED, CHIPS_HEADING } from "../lib/copy";
import styles from "./reason-chips.module.css";

type ChipKind = "added" | "removed" | "kept";

function labelOf(feature: string, reasons: readonly ReasonCode[]): string | undefined {
  return reasons.find((reason) => reason.feature === feature)?.label_vi_short;
}

// The reason-change chips: each feature of `difference.reason_codes`, labelled by the short label of the same
// feature in the scenario reasons (added, kept) or the base reasons (removed). A feature with no label is not shown,
// so a raw feature name never reaches the screen.
export function ReasonChips({ difference }: { difference: Difference }) {
  const groups: Array<{ kind: ChipKind; word: string; features: readonly string[]; reasons: readonly ReasonCode[] }> = [
    { kind: "added", word: CHIP_ADDED, features: difference.reason_codes.added, reasons: difference.scenario.reason_codes },
    { kind: "removed", word: CHIP_REMOVED, features: difference.reason_codes.removed, reasons: difference.base.reason_codes },
    { kind: "kept", word: CHIP_KEPT, features: difference.reason_codes.kept, reasons: difference.scenario.reason_codes },
  ];
  return (
    <div className={styles.block}>
      <h4 className={styles.heading}>{CHIPS_HEADING}</h4>
      <ul className={styles.chips}>
        {groups.map((group) => group.features.map((feature) => {
          const label = labelOf(feature, group.reasons);
          return label === undefined ? null : (
            <li key={`${group.kind}-${feature}`} className={`${styles.chip} ${styles[group.kind]}`}>
              <span className={styles.word}>{group.word}</span> {label}
            </li>
          );
        }))}
      </ul>
    </div>
  );
}
