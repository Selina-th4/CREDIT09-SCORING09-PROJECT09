import { Skeleton } from "../../../components/skeleton";
import { LOADING_SENTENCE } from "../../../lib/copy";

// ST-1: the final layout of S2 kept, with a placeholder in each box and the loading sentence for screen readers.
export default function ProfileLoading() {
  return (
    <main className="page" aria-busy="true">
      <div className="page-head">
        <p className="lede" role="status">{LOADING_SENTENCE}</p>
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
