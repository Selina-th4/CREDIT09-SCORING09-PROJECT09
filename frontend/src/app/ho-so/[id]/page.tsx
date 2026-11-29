import type { Metadata } from "next";
import Link from "next/link";

import { DemoDataBadge } from "../../../components/demo-data-badge";
import { FullPageMessage } from "../../../components/full-page-message";
import type { ApplicationResult } from "../../../lib/api-types";
import {
  BACK_TO_LOOKUP,
  NOT_READY_HEADING,
  NOT_READY_SENTENCE,
  OWN_SENTENCES,
  PAGE_TITLE_PROFILE,
  PROFILE_HEADING,
  PROFILE_NOT_FOUND_HEADING,
  RETRY_LABEL,
  SYSTEM_FAULT_HEADING,
  SYSTEM_FAULT_SENTENCE,
  UNREACHABLE_HEADING,
  UNREACHABLE_SENTENCE,
} from "../../../lib/copy";
import { checkEnvelope } from "../../../lib/envelope";
import { type Outcome, type ScreenState, stateOf } from "../../../lib/state";
import { getApplication, getAssessment, type UpstreamResult } from "../../../server/api-client";
import { readSource } from "../../../server/settings";

export const metadata: Metadata = { title: PAGE_TITLE_PROFILE };

function outcomeOf(result: UpstreamResult): Outcome {
  return result.kind === "response"
    ? { kind: "response", httpStatus: result.httpStatus, check: checkEnvelope(result.body) }
    : result;
}

// The page-level states, in the order in which one of them replaces the whole page.
const PAGE_STATES: readonly ScreenState[] = ["ST-5", "ST-6", "ST-4", "ST-15"];

// S2: the profile result. This frame holds the upstream calls and the whole-page states; the ledger, the reasons,
// the waterfall and the What-if panel are placed inside it.
export default async function ProfilePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const fixtures = readSource().kind === "fixtures";
  const [profileResult, assessmentResult] = await Promise.all([getApplication(id), getAssessment(id)]);
  const profileOutcome = outcomeOf(profileResult);
  const profileState = stateOf({ endpoint: "profile", outcome: profileOutcome, classOf: () => undefined });
  const assessmentState = stateOf({
    endpoint: "assessment",
    outcome: outcomeOf(assessmentResult),
    classOf: () => undefined,
  });
  const pageState = PAGE_STATES.find((state) => state === profileState || state === assessmentState);
  const retry = <a className="button" href={`/ho-so/${encodeURIComponent(id)}`}>{RETRY_LABEL}</a>;
  const back = <Link className="button" href="/">{BACK_TO_LOOKUP}</Link>;

  if (pageState === "ST-5") {
    return <FullPageMessage heading={UNREACHABLE_HEADING} sentence={UNREACHABLE_SENTENCE} action={retry} />;
  }
  if (pageState === "ST-6") {
    return <FullPageMessage heading={NOT_READY_HEADING} sentence={NOT_READY_SENTENCE} action={retry} />;
  }
  if (pageState === "ST-4") {
    const sentence = OWN_SENTENCES["application-not-found"]?.({ identifier: id }, null);
    return <FullPageMessage heading={PROFILE_NOT_FOUND_HEADING} sentence={sentence} action={back} />;
  }
  if (pageState === "ST-15" || profileState !== "loaded"
      || profileOutcome.kind !== "response" || !profileOutcome.check.ok) {
    return <FullPageMessage heading={SYSTEM_FAULT_HEADING} sentence={SYSTEM_FAULT_SENTENCE} />;
  }

  const profile = profileOutcome.check.envelope.result as ApplicationResult;
  const nameMark = fixtures ? { "data-api-path": "result.display_name" } : {};

  return (
    <main className="page">
      <div className="page-head">
        <div>
          <h1>{PROFILE_HEADING}</h1>
          <p className="lede" {...nameMark}>{profile.display_name}</p>
        </div>
        <div className="page-head-meta">
          {profile.synthetic === true ? <DemoDataBadge /> : null}
        </div>
      </div>
    </main>
  );
}
