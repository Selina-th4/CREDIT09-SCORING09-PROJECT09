import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

import { DemoDataBadge } from "../components/demo-data-badge";
import { FullPageMessage } from "../components/full-page-message";
import { Notice } from "../components/notice";
import type { ApplicationsResult } from "../lib/api-types";
import { copyFor, ownSentence } from "../lib/copy";
import { checkEnvelope } from "../lib/envelope";
import { type Outcome, stateOf } from "../lib/state";
import { getApplications, type UpstreamResult } from "../server/api-client";
import { FIXTURE_SCENARIOS } from "../server/fixture-transport";
import { pageLanguage } from "../server/language";
import { readSource } from "../server/settings";

export async function generateMetadata(): Promise<Metadata> {
  return { title: copyFor(await pageLanguage()).lookupHeading };
}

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

// S1: the demo profiles, the search box, and the empty, empty-list and service states, in the page language.
export default async function LookupPage({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  const typed = single(params["ma"]);
  const language = await pageLanguage();
  const copy = copyFor(language);
  // "." and ".." are not one path segment (an address would resolve them away), and neither is an identifier holding
  // "/" (a server that decodes the path reads two segments), so they are answered here as a profile not found, with
  // no upstream call.
  if (typed === "." || typed === ".." || (typed !== undefined && typed.includes("/"))) {
    const sentence = ownSentence("application-not-found", { identifier: typed }, null, language);
    return (
      <FullPageMessage heading={copy.profileNotFoundHeading} sentence={sentence}
        action={<Link className="button" href="/">{copy.backToLookup}</Link>} />
    );
  }
  if (typed !== undefined && typed !== "") {
    redirect(`/ho-so/${encodeURIComponent(typed)}`);
  }
  const scenario = scenarioOf(single(params["kich-ban"]));
  const outcome = outcomeOf(await getApplications(scenario));
  const state = stateOf({ endpoint: "list", outcome, classOf: () => undefined });
  const here = scenario === undefined ? "/" : `/?kich-ban=${encodeURIComponent(scenario)}`;
  const retry = <a className="button" href={here}>{copy.retryLabel}</a>;

  if (state === "ST-5") {
    return <FullPageMessage heading={copy.unreachableHeading} sentence={copy.unreachableSentence} action={retry} />;
  }
  if (state === "ST-6") {
    return <FullPageMessage heading={copy.notReadyHeading} sentence={copy.notReadySentence} action={retry} />;
  }
  if (state !== "loaded" && state !== "ST-3") {
    return <FullPageMessage heading={copy.errorHeading} sentence={copy.systemFaultSentence} />;
  }

  const applications = state === "loaded" && outcome.kind === "response" && outcome.check.ok
    ? (outcome.check.envelope.result as ApplicationsResult).applications
    : [];

  return (
    <main className="page">
      <div className="page-head">
        <div>
          <h1>{copy.lookupHeading}</h1>
          {state === "ST-3" ? null : <p className="lede">{copy.emptySentence}</p>}
        </div>
      </div>
      <form className="lookup-search" action="/" method="get">
        <label htmlFor="ma-ho-so">{copy.searchLabel}</label>
        <input id="ma-ho-so" type="search" name="ma" autoComplete="off" spellCheck={false} />
      </form>
      <section aria-labelledby="danh-sach-ho-so">
        <h2 id="danh-sach-ho-so">{copy.profileListHeading}</h2>
        {state === "ST-3" ? (
          <Notice kind="info" language={language}>{copy.emptyListSentence}</Notice>
        ) : (
          <ul className="profile-list">
            {applications.map((application) => (
              <li key={application.id}>
                <Link className="profile-link" href={`/ho-so/${encodeURIComponent(application.id)}`}>
                  <span>{application.display_name}</span>
                  {application.synthetic === true ? <DemoDataBadge language={language} /> : null}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
