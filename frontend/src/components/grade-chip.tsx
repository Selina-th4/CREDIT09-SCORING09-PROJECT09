import type { GradeInfo } from "../lib/api-types";
import { gradeNameOf } from "../lib/copy";
import type { Language } from "../lib/language";
import { gradeSteps } from "../lib/placement";
import styles from "./grade-chip.module.css";

// The grade: its code in the chip, its name beside it in the page language (the served Vietnamese name, or the
// English name of the served code), and a step scale of `count` steps with step `rank` active (hidden from screen
// readers; the name carries the meaning). Every value comes from `grade_info`.
export function GradeChip({ grade, mark, language }: { grade: GradeInfo; mark: boolean; language: Language }) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const steps = gradeSteps(grade.rank, grade.count);
  const name = gradeNameOf(grade, language);
  return (
    <div className={styles.grade}>
      <div className={styles.row}>
        <span className={styles.chip} {...at("result.grade_info.code")}>{grade.code}</span>
        {name === null ? null : (
          <span className={styles.name} {...(language === "vi" ? at("result.grade_info.name_vi") : {})}>{name}</span>
        )}
      </div>
      {steps === null ? null : (
        <div className={styles.scale} aria-hidden="true">
          {steps.map((step, index) => (
            <span key={`${index}`} className={`${styles.step} ${styles[step]}`} />
          ))}
        </div>
      )}
    </div>
  );
}
