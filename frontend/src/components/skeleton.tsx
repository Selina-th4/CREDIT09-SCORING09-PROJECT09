import styles from "./skeleton.module.css";

export type SkeletonShape = "cell" | "panel" | "line";

// A placeholder box of the final size of the content it stands for; hidden from screen readers, which hear the
// loading sentence instead. The shimmer stops under prefers-reduced-motion (global rule).
export function Skeleton({ shape }: { shape: SkeletonShape }) {
  return <div className={`${styles.box} ${styles[shape]}`} aria-hidden="true" />;
}
