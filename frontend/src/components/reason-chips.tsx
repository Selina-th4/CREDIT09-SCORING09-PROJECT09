import type { Difference, ReasonCode } from "../lib/api-types";
import { copyFor, labelOf } from "../lib/copy";
import type { Language } from "../lib/language";
import styles from "./reason-chips.module.css";

type ChipKind = "added" | "removed" | "kept";

function labelIn(feature: string, reasons: readonly ReasonCode[], language: Language): string | undefined {
  const reason = reasons.find((entry) => entry.feature === feature);
  return reason === undefined ? undefined : labelOf(reason, language);
}

// The reason-change chips: each feature of `difference.reason_codes`, labelled in the page language by the label of
// the same feature in the scenario reasons (added, kept) or the base reasons (removed). A feature with no label is not
// shown, so a raw feature name never reaches the screen.
export function ReasonChips({ difference, language }: { difference: Difference; language: Language }) {
  const copy = copyFor(language);
  const groups: Array<{ kind: ChipKind; word: string; features: readonly string[]; reasons: readonly ReasonCode[] }> = [
    { kind: "added", word: copy.chipAdded, features: difference.reason_codes.added, reasons: difference.scenario.reason_codes },
    { kind: "removed", word: copy.chipRemoved, features: difference.reason_codes.removed, reasons: difference.base.reason_codes },
    { kind: "kept", word: copy.chipKept, features: difference.reason_codes.kept, reasons: difference.scenario.reason_codes },
  ];
  return (
    <div className={styles.block}>
      <h4 className={styles.heading}>{copy.chipsHeading}</h4>
      <ul className={styles.chips}>
        {groups.map((group) => group.features.map((feature) => {
          const label = labelIn(feature, group.reasons, language);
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
