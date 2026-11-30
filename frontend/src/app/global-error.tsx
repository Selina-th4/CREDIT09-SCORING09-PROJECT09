"use client";

import { useEffect, useState } from "react";

import { Footer } from "../components/footer";
import { FullPageMessage } from "../components/full-page-message";
import { TopBar } from "../components/top-bar";
import { copyFor } from "../lib/copy";
import { type Language, languageFromCookieText } from "../lib/language";
import "../styles/globals.css";

// ST-17 for the root layout: it renders its own document. The server setting cannot be read here, so the top bar
// shows the brand only and the page language is read from the document cookie; one sentence, no detail of the error.
export default function GlobalError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  const [language, setLanguage] = useState<Language>("vi");
  useEffect(() => {
    setLanguage(languageFromCookieText(document.cookie));
  }, []);
  const copy = copyFor(language);
  return (
    <html lang={language}>
      <body>
        <title>{copy.errorHeading}</title>
        <TopBar language={language} />
        <FullPageMessage
          heading={copy.errorHeading}
          sentence={copy.systemFaultSentence}
          alert
          action={<button type="button" className="button" onClick={() => reset()}>{copy.retryLabel}</button>}
        />
        <Footer language={language} />
      </body>
    </html>
  );
}
