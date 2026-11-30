"use client";

import { useEffect, useState } from "react";

import { FullPageMessage } from "../components/full-page-message";
import { copyFor } from "../lib/copy";
import { type Language, languageFromCookieText } from "../lib/language";

// ST-17: the error boundary of the pages, in the shared layout; one sentence, no detail of the error is shown. The
// boundary renders in the browser, so the page language is read from the document cookie.
export default function PageError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  const [language, setLanguage] = useState<Language>("vi");
  useEffect(() => {
    setLanguage(languageFromCookieText(document.cookie));
  }, []);
  const copy = copyFor(language);
  return (
    <>
      <title>{copy.errorHeading}</title>
      <FullPageMessage
        heading={copy.errorHeading}
        sentence={copy.systemFaultSentence}
        alert
        action={<button type="button" className="button" onClick={() => reset()}>{copy.retryLabel}</button>}
      />
    </>
  );
}
