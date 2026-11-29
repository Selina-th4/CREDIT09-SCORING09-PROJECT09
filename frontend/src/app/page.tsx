import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { DemoDataBadge } from "../components/demo-data-badge";
import { FullPageMessage } from "../components/full-page-message";
import { Notice } from "../components/notice";
import type { ApplicationsResult } from "../lib/api-types";
import {
  EMPTY_LIST_SENTENCE,
  EMPTY_SENTENCE,
  LOOKUP_HEADING,
  NOT_READY_HEADING,
  NOT_READY_SENTENCE,
  PAGE_TITLE_LOOKUP,
  PROFILE_LIST_HEADING,
  RETRY_LABEL,
  SEARCH_LABEL,
  SYSTEM_FAULT_HEADING,
  SYSTEM_FAULT_SENTENCE,
  UNREACHABLE_HEADING,
  UNREACHABLE_SENTENCE,
} from "../lib/copy";
import { checkEnvelope } from "../lib/envelope";
import { type Outcome, stateOf } from "../lib/state";
import { getApplications, type UpstreamResult } from "../server/api-client";
import { FIXTURE_SCENARIOS } from "../server/fixture-transport";
import { readSource } from "../server/settings";

export const metadata: Metadata = { title: PAGE_TITLE_LOOKUP };

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function single(value: string | string[] | undefined): string | undefined {
  return typeof value === "string" ? value : undefined;
}

function outcomeOf(result: UpstreamResult): Outcome {
  return result.kind === "response"
    ? { kind: "response", httpStatus: result.httpStatus, check: checkEnvelope(result.body) }
    : result;
}

// A fixture scenario is taken from the address only in fixture mode and only when it is a known scenario name.
function scenarioOf(name: string | undefined): string | undefined {
  if (name === undefined || readSource().kind !== "fixtures") {
    return undefined;
  }
  return Object.hasOwn(FIXTURE_SCENARIOS, name) ? name : undefined;
}

// S1: the demo profiles, the search box, and the empty, empty-list and service states.
export default async function LookupPage({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  const typed = single(params["ma"]);
  if (typed !== undefined && typed !== "") {
    redirect(`/ho-so/${encodeURIComponent(typed)}`);
  }
  const scenario = scenarioOf(single(params["kich-ban"]));
  const outcome = outcomeOf(await getApplications(scenario));
  const state = stateOf({ endpoint: "list", outcome, classOf: () => undefined });
  const here = scenario === undefined ? "/" : `/?kich-ban=${encodeURIComponent(scenario)}`;
  const retry = <a className="button" href={here}>{RETRY_LABEL}</a>;

  if (state === "ST-5") {
    return <FullPageMessage heading={UNREACHABLE_HEADING} sentence={UNREACHABLE_SENTENCE} action={retry} />;
  }
  if (state === "ST-6") {
    return <FullPageMessage heading={NOT_READY_HEADING} sentence={NOT_READY_SENTENCE} action={retry} />;
  }
  if (state !== "loaded" && state !== "ST-3") {
    return <FullPageMessage heading={SYSTEM_FAULT_HEADING} sentence={SYSTEM_FAULT_SENTENCE} />;
  }

  const applications = state === "loaded" && outcome.kind === "response" && outcome.check.ok
    ? (outcome.check.envelope.result as ApplicationsResult).applications
    : [];

  return (
    <main className="page">
      <div className="page-head">
        <div>
          <h1>{LOOKUP_HEADING}</h1>
          <p className="lede">{EMPTY_SENTENCE}</p>
        </div>
      </div>
      <form className="lookup-search" action="/" method="get">
        <label htmlFor="ma-ho-so">{SEARCH_LABEL}</label>
        <input id="ma-ho-so" type="search" name="ma" autoComplete="off" spellCheck={false} />
      </form>
      <section aria-labelledby="danh-sach-ho-so">
        <h2 id="danh-sach-ho-so">{PROFILE_LIST_HEADING}</h2>
        {state === "ST-3" ? (
          <Notice kind="info">{EMPTY_LIST_SENTENCE}</Notice>
        ) : (
          <ul className="profile-list">
            {applications.map((application) => (
              <li key={application.id}>
                <Link className="profile-link" href={`/ho-so/${encodeURIComponent(application.id)}`}>
                  <span>{application.display_name}</span>
                  {application.synthetic === true ? <DemoDataBadge /> : null}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
