import type { Metadata } from "next";
import Link from "next/link";

import { FullPageMessage } from "../components/full-page-message";
import { copyFor } from "../lib/copy";
import { pageLanguage } from "../server/language";

export async function generateMetadata(): Promise<Metadata> {
  return { title: copyFor(await pageLanguage()).pageTitleNotFound };
}

// ST-16: an unknown path of the interface, in the shared layout and the page language.
export default async function NotFound() {
  const copy = copyFor(await pageLanguage());
  return (
    <FullPageMessage
      heading={copy.pageNotFoundSentence}
      action={<Link className="button" href="/">{copy.backToLookup}</Link>}
    />
  );
}
