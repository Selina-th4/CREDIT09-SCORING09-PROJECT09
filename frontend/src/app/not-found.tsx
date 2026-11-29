import type { Metadata } from "next";
import Link from "next/link";

import { FullPageMessage } from "../components/full-page-message";
import { BACK_TO_LOOKUP, PAGE_NOT_FOUND_SENTENCE, PAGE_TITLE_NOT_FOUND } from "../lib/copy";

export const metadata: Metadata = { title: PAGE_TITLE_NOT_FOUND };

// ST-16: an unknown path of the interface, in the shared layout.
export default function NotFound() {
  return (
    <FullPageMessage
      heading={PAGE_NOT_FOUND_SENTENCE}
      action={<Link className="button" href="/">{BACK_TO_LOOKUP}</Link>}
    />
  );
}
