"use client";

import { Footer } from "../components/footer";
import { FullPageMessage } from "../components/full-page-message";
import { TopBar } from "../components/top-bar";
import { ERROR_PAGE_HEADING, PAGE_TITLE_ERROR, RETRY_LABEL, SYSTEM_FAULT_SENTENCE } from "../lib/copy";
import "../styles/globals.css";

// ST-17 for the root layout: it renders its own document. The server setting cannot be read here, so the top bar
// shows the brand only; one sentence, no detail of the error.
export default function GlobalError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <html lang="vi">
      <body>
        <title>{PAGE_TITLE_ERROR}</title>
        <TopBar />
        <FullPageMessage
          heading={ERROR_PAGE_HEADING}
          sentence={SYSTEM_FAULT_SENTENCE}
          alert
          action={<button type="button" className="button" onClick={() => reset()}>{RETRY_LABEL}</button>}
        />
        <Footer />
      </body>
    </html>
  );
}
