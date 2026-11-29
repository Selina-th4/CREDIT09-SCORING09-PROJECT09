import type { Metadata } from "next";
import Link from "next/link";

import { DemoDataBadge } from "../../../components/demo-data-badge";
import { FullPageMessage } from "../../../components/full-page-message";
import { Ledger } from "../../../components/ledger";
import { Notice } from "../../../components/notice";
import { ReasonList } from "../../../components/reason-list";
import { Waterfall } from "../../../components/waterfall";
import { WhatIfPanel } from "../../../components/what-if-panel";
import type {
  ApplicationResult,
  AssessmentResult,
  CodeEntry,
  CodesResult,
  RulesResult,
} from "../../../lib/api-types";
import {
  ASSESSMENT_REFUSED_SENTENCE,
  BACK_TO_LOOKUP,
  EXPLANATION_HEADING,
  NOT_READY_HEADING,
  NOT_READY_SENTENCE,
  OWN_SENTENCES,
  PAGE_TITLE_PROFILE,
  PROFILE_HEADING,
  PROFILE_NOT_FOUND_HEADING,
  RETRY_LABEL,
  RULES_FAILED_SENTENCE,
  SYSTEM_FAULT_HEADING,
  SYSTEM_FAULT_SENTENCE,
  UNREACHABLE_HEADING,
  UNREACHABLE_SENTENCE,
  WHATIF_DISABLED_SENTENCE,
  WHATIF_HEADING,
} from "../../../lib/copy";
import { checkEnvelope } from "../../../lib/envelope";
import { type Outcome, type ScreenState, stateOf } from "../../../lib/state";
import {
  getApplication,
  getAssessment,
  getCodes,
  getRules,
  type UpstreamResult,
} from "../../../server/api-client";
import { readSource } from "../../../server/settings";

export const metadata: Metadata = { title: PAGE_TITLE_PROFILE };

function outcomeOf(result: UpstreamResult): Outcome {
  return result.kind === "response"
    ? { kind: "response", httpStatus: result.httpStatus, check: checkEnvelope(result.body) }
    : result;
}

// The served code list, or null when /codes did not answer with the ready envelope.
function codesOf(outcome: Outcome): readonly CodeEntry[] | null {
  if (outcome.kind !== "response" || !outcome.check.ok || outcome.httpStatus !== 200
      || outcome.check.envelope.status !== "ready" || outcome.check.envelope.result === null) {
    return null;
  }
  return (outcome.check.envelope.result as CodesResult).codes;
}

// The page-level states, in the order in which one of them replaces the whole page.
const PAGE_STATES: readonly ScreenState[] = ["ST-5", "ST-6", "ST-4", "ST-15"];

const EXPLANATION_HEADING_ID = "vi-sao-co-ket-qua";
const WHATIF_HEADING_ID = "thu-kich-ban";

// S2 with S3: the profile result. The frame holds the upstream calls and the whole-page states; then the ledger,
// the explanation panel (reasons and waterfall) and the What-if panel, ST-7 when the assessment is refused, and
// ST-14 in the What-if panel when the rules or the code list cannot be loaded.
export default async function ProfilePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const fixtures = readSource().kind === "fixtures";
  // The identifier is also the fixture scenario argument of the two calls that carry no identifier.
  const [profileResult, assessmentResult, rulesResult, codesResult] = await Promise.all([
    getApplication(id),
    getAssessment(id),
    getRules(id),
    getCodes(id),
  ]);
  const profileOutcome = outcomeOf(profileResult);
  const assessmentOutcome = outcomeOf(assessmentResult);
  const rulesOutcome = outcomeOf(rulesResult);
  const profileState = stateOf({ endpoint: "profile", outcome: profileOutcome, classOf: () => undefined });
  const assessmentState = stateOf({ endpoint: "assessment", outcome: assessmentOutcome, classOf: () => undefined });
  const rulesState = stateOf({ endpoint: "rules", outcome: rulesOutcome, classOf: () => undefined });
  const codes = codesOf(outcomeOf(codesResult));
  const pageState = PAGE_STATES.find((state) => state === profileState || state === assessmentState);
  const here = `/ho-so/${encodeURIComponent(id)}`;
  const retry = <a className="button" href={here}>{RETRY_LABEL}</a>;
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
  if (pageState === "ST-15" || profileState !== "loaded" || profileOutcome.kind !== "response"
      || !profileOutcome.check.ok || (assessmentState !== "loaded" && assessmentState !== "ST-7")) {
    return <FullPageMessage heading={SYSTEM_FAULT_HEADING} sentence={SYSTEM_FAULT_SENTENCE} />;
  }

  const profile = profileOutcome.check.envelope.result as ApplicationResult;
  const assessment = assessmentState === "loaded" && assessmentOutcome.kind === "response" && assessmentOutcome.check.ok
    ? (assessmentOutcome.check.envelope.result as AssessmentResult)
    : null;
  const rules = rulesState === "loaded" && rulesOutcome.kind === "response" && rulesOutcome.check.ok
    ? (rulesOutcome.check.envelope.result as RulesResult)
    : null;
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
      {assessment === null ? (
        <>
          <Notice kind="refusal">{ASSESSMENT_REFUSED_SENTENCE}</Notice>
          <div className="main-grid">
            <section className="panel" aria-labelledby={WHATIF_HEADING_ID}>
              <h2 id={WHATIF_HEADING_ID}>{WHATIF_HEADING}</h2>
              <Notice kind="info">{WHATIF_DISABLED_SENTENCE}</Notice>
            </section>
          </div>
        </>
      ) : (
        <>
          <Ledger result={assessment} mark={fixtures} />
          <div className="main-grid">
            <section className="panel" aria-labelledby={EXPLANATION_HEADING_ID}>
              <h2 id={EXPLANATION_HEADING_ID}>{EXPLANATION_HEADING}</h2>
              <ReasonList reasons={assessment.reason_codes} decimals={assessment.decimals} mark={fixtures} />
              <Waterfall result={assessment} mark={fixtures} />
            </section>
            <section className="panel" aria-labelledby={WHATIF_HEADING_ID}>
              <h2 id={WHATIF_HEADING_ID}>{WHATIF_HEADING}</h2>
              {rules === null || codes === null ? (
                <>
                  <Notice kind="info">{RULES_FAILED_SENTENCE}</Notice>
                  {retry}
                </>
              ) : (
                <WhatIfPanel id={id} rules={rules} fields={profile.fields} codes={codes} mark={fixtures} />
              )}
            </section>
          </div>
        </>
      )}
    </main>
  );
}
