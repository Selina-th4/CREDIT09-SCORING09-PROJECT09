import type { GradeInfo } from "../lib/api-types";
import { gradeSteps } from "../lib/placement";
import styles from "./grade-chip.module.css";

// The grade: its code in the chip, its name beside it, and a step scale of `count` steps with step `rank` active
// (hidden from screen readers; the name carries the meaning). Every value comes from `grade_info`.
export function GradeChip({ grade, mark }: { grade: GradeInfo; mark: boolean }) {
  const at = (path: string) => (mark ? { "data-api-path": path } : {});
  const steps = gradeSteps(grade.rank, grade.count);
  return (
    <div className={styles.grade}>
      <div className={styles.row}>
        <span className={styles.chip} {...at("result.grade_info.code")}>{grade.code}</span>
        <span className={styles.name} {...at("result.grade_info.name_vi")}>{grade.name_vi}</span>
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
