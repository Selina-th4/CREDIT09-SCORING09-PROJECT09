import { Skeleton } from "../../../components/skeleton";
import { copyFor } from "../../../lib/copy";
import { pageLanguage } from "../../../server/language";

// ST-1: the final layout of S2 kept, with a placeholder in each box and the loading sentence of the page language
// for screen readers.
export default async function ProfileLoading() {
  const copy = copyFor(await pageLanguage());
  return (
    <main className="page" aria-busy="true">
      <div className="page-head">
        <p className="lede" role="status">{copy.loadingSentence}</p>
      </div>
      <div className="ledger-grid">
        <Skeleton shape="cell" />
        <Skeleton shape="cell" />
        <Skeleton shape="cell" />
      </div>
      <div className="main-grid">
        <Skeleton shape="panel" />
        <Skeleton shape="panel" />
      </div>
    </main>
  );
}
