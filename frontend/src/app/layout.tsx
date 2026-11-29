import type { Metadata } from "next";
import type { ReactNode } from "react";

import { Footer } from "../components/footer";
import { TopBar } from "../components/top-bar";
import { PRODUCT_BRAND, PRODUCT_DESCRIPTOR } from "../lib/copy";
import { readSource } from "../server/settings";
import "../styles/globals.css";

export const metadata: Metadata = {
  title: `${PRODUCT_BRAND} · ${PRODUCT_DESCRIPTOR}`,
  description: "Thẩm định tín dụng mô phỏng trên hồ sơ minh hoạ.",
};

// The source setting is read on every request, never fixed at build time.
export const dynamic = "force-dynamic";

// Applies the stored theme choice before the first paint; the key is the one the theme toggle writes.
const THEME_SCRIPT =
  "try{var t=window.localStorage.getItem('credit09-theme');if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}}catch(e){}";

export default function RootLayout({ children }: { children: ReactNode }) {
  const source = readSource();
  // Fixture mode switched off with no API base calls nothing; the line still names the service the setting asks for.
  const sourceKind = source.kind === "fixtures" ? "fixtures" : "service";
  return (
    <html lang="vi" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body>
        <TopBar source={sourceKind} />
        {children}
        <Footer />
      </body>
    </html>
  );
}
