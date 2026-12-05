import { DemoDataBadge } from "../../../components/demo-data-badge";
import gradeStyles from "../../../components/grade-chip.module.css";
import ledgerStyles from "../../../components/ledger.module.css";
import { SimulatedBadge } from "../../../components/simulated-badge";
import { Skeleton } from "../../../components/skeleton";
import { copyFor } from "../../../lib/copy";
import { pageLanguage } from "../../../server/language";

// ST-1: the final layout of S2 kept. The page head, the ledger frame with its three cells and labels, and the main
// grid have the boxes of the loaded page, so nothing moves when the result arrives; each value is a quiet block of
// the same line height, and the loading sentence of the page language is the only text screen readers hear.
export default async function ProfileLoading() {
  const language = await pageLanguage();
  const copy = copyFor(language);
  return (
    <main className="page" aria-busy="true">
      <div className="page-head">
        <div>
          <h1 aria-hidden="true">{copy.profileHeading}</h1>
          <p className="lede" role="status">{copy.loadingSentence}</p>
        </div>
        <div className="page-head-meta placeholder-hidden" aria-hidden="true">
          <DemoDataBadge language={language} />
        </div>
      </div>
      <div className="ledger-grid">
        <div className={ledgerStyles.ledger} aria-hidden="true">
          <div className={ledgerStyles.cell}>
            <h2 className={ledgerStyles.label}>
              {copy.scoreLabel} <SimulatedBadge language={language} />
            </h2>
            <p className={ledgerStyles.figure}>
              <span className={ledgerStyles.placeholder}>0</span>
              <span className={ledgerStyles.unit}>&nbsp;{copy.scoreUnit}</span>
            </p>
          </div>
          <div className={ledgerStyles.cell}>
            <h2 className={ledgerStyles.label}>{copy.gradeLabel}</h2>
            <div className={gradeStyles.grade}>
              <div className={gradeStyles.row}>
                <span className={`${gradeStyles.chip} ${ledgerStyles.placeholder} placeholder-chip`}>0</span>
              </div>
              <div className={gradeStyles.scale}>
                <span className={`${gradeStyles.step} ${gradeStyles.inactive}`} />
              </div>
            </div>
          </div>
          <div className={ledgerStyles.cell}>
            <h2 className={ledgerStyles.label}>
              {copy.limitLabel} <SimulatedBadge language={language} />
            </h2>
            <p className={ledgerStyles.figure}>
              <span className={ledgerStyles.placeholder}>0</span>
              <span className={ledgerStyles.unit}>&nbsp;{copy.amountUnit}</span>
            </p>
          </div>
        </div>
      </div>
      <div className="main-grid">
        <Skeleton shape="panel" />
        <Skeleton shape="panel" />
      </div>
    </main>
  );
}
