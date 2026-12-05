import { copyFor, PRODUCT_BRAND } from "../lib/copy";
import type { Language } from "../lib/language";
import { DemoDataBadge } from "./demo-data-badge";
import { SettingsMenu } from "./settings-menu";
import styles from "./top-bar.module.css";

export type SourceKind = "fixtures" | "service";

// The top bar: brand, profile search, the line that names the source the interface calls (never an address), and
// the settings menu (language and theme). With no source given (the root error page) only the brand is shown.
export function TopBar({ source, language }: { source?: SourceKind; language: Language }) {
  const copy = copyFor(language);
  return (
    <header className={styles.bar}>
      <div className={styles.inner}>
        <a className={styles.brand} href="/">
          <span className={styles.mark} aria-hidden="true">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M3 12V4h4.5a2.5 2.5 0 010 5H3m5 0l3.5 3" stroke="currentColor" strokeWidth="1.6"
                strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
          <span className={styles.name}>
            {PRODUCT_BRAND}
            <span className={styles.dot} aria-hidden="true"> · </span>
            <small className={styles.descriptor}>{copy.productDescriptor}</small>
          </span>
        </a>
        {source === undefined ? null : (
          <>
            <form className={`${styles.search} top-bar-search`} action="/" method="get" role="search">
              <svg className={styles.searchIcon} width="18" height="18" viewBox="0 0 20 20" fill="none"
                aria-hidden="true">
                <circle cx="9" cy="9" r="6" stroke="currentColor" strokeWidth="1.6" />
                <path d="M13.5 13.5L17 17" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
              </svg>
              <input className={styles.searchInput} type="search" name="ma" aria-label={copy.searchLabel}
                placeholder={copy.searchLabel} autoComplete="off" spellCheck={false} />
            </form>
            <p className={styles.source}>
              <span>{source === "fixtures" ? copy.sourceFixtures : copy.sourceService}</span>
              {source === "fixtures" ? <DemoDataBadge language={language} /> : null}
            </p>
            <div className={styles.settings}>
              <SettingsMenu language={language} />
            </div>
          </>
        )}
      </div>
    </header>
  );
}
