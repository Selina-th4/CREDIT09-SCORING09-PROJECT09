import type { Metadata } from "next";
import type { ReactNode } from "react";

import { Footer } from "../components/footer";
import { TopBar } from "../components/top-bar";
import { copyFor, PRODUCT_BRAND } from "../lib/copy";
import { pageLanguage } from "../server/language";
import { readSource } from "../server/settings";
import "../styles/globals.css";

// The page title and the page description of the page language, both from the copy module.
export async function generateMetadata(): Promise<Metadata> {
  const copy = copyFor(await pageLanguage());
  return {
    title: `${PRODUCT_BRAND} · ${copy.productDescriptor}`,
    description: copy.pageDescription,
  };
}

// The source setting and the language cookie are read on every request, never fixed at build time.
export const dynamic = "force-dynamic";

// Applies the stored theme choice before the first paint; the key is the one the settings menu writes.
const THEME_SCRIPT =
  "try{var t=window.localStorage.getItem('credit09-theme');if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}}catch(e){}";

export default async function RootLayout({ children }: { children: ReactNode }) {
  const source = readSource();
  const language = await pageLanguage();
  // Fixture mode switched off with no API base calls nothing; the line still names the service the setting asks for.
  const sourceKind = source.kind === "fixtures" ? "fixtures" : "service";
  return (
    <html lang={language} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body>
        <TopBar source={sourceKind} language={language} />
        {children}
        <Footer language={language} />
      </body>
    </html>
  );
}
