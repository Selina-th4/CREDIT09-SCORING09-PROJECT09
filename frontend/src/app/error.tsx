"use client";

import { FullPageMessage } from "../components/full-page-message";
import { ERROR_PAGE_HEADING, PAGE_TITLE_ERROR, RETRY_LABEL, SYSTEM_FAULT_SENTENCE } from "../lib/copy";

// ST-17: the error boundary of the pages, in the shared layout; one sentence, no detail of the error is shown.
export default function PageError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <>
      <title>{PAGE_TITLE_ERROR}</title>
      <FullPageMessage
        heading={ERROR_PAGE_HEADING}
        sentence={SYSTEM_FAULT_SENTENCE}
        alert
        action={<button type="button" className="button" onClick={() => reset()}>{RETRY_LABEL}</button>}
      />
    </>
  );
}
