import { expect, type Page, test } from "@playwright/test";

import { gotoErrorPage, gotoLoaded, phoneWidthProblems } from "./support/page-checks";

// Target sizes: every input (a radio by its whole label row), every main button, the settings button and every link
// drawn as a button is at least 44 px high, at desktop, tablet and phone width, in both languages, on the lookup page,
// a profile page with the settings panel open and the full-page states. The top bar keeps its measures (at least
// 64 px high, the search at most 420 px wide, its icon centred in the input) and the settings panel its place.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

type Language = "vi" | "en";
const LANGUAGES: readonly Language[] = ["vi", "en"];

const MIN_TARGET = 44;
const MIN_BAR = 64;
const MAX_SEARCH = 420;
const PANEL_WIDTH = 260;
const PHONE_GUTTER = 16;
const TOLERANCE = 1;

// Screen texts, written here by hand (never read from the copy module).
const ERROR_HEADING: Readonly<Record<Language, string>> = { vi: "Đã xảy ra sự cố", en: "Something went wrong" };
const RUN: Readonly<Record<Language, string>> = { vi: "Chạy kịch bản", en: "Run scenario" };

const PROFILE_PATH = "/ho-so/mh-01";
const ERROR_PATH = "/ho-so/kb-loi-hien-thi";
const PAGES: readonly string[] = [
  "/",
  PROFILE_PATH,
  "/ho-so/khong-co-minh-hoa",
  "/ho-so/kb-mat-ket-noi",
  "/ho-so/kb-quy-tac-loi",
  ERROR_PATH,
  "/duong-dan-khong-co-minh-hoa",
];

const WIDTHS = [
  { name: "desktop 1440 × 900", width: 1440, use: { viewport: { width: 1440, height: 900 } } },
  { name: "tablet 1024 × 1366", width: 1024, use: { viewport: { width: 1024, height: 1366 } } },
  {
    name: "phone 390 × 844",
    width: 390,
    use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3 },
  },
] as const;

interface Target {
  readonly kind: string;
  readonly name: string;
  readonly height: number;
  readonly drawn: boolean;
}

// Every input, button, link drawn as a button and disclosure summary of the page, with the height of the box a
// pointer aims at: a radio's whole label row, any other element its own box.
async function targets(page: Page): Promise<Target[]> {
  return page.evaluate(() => Array.from(document.querySelectorAll("input, button, a.button, summary")).map((element) => {
    let kind = "main button";
    let box: Element = element;
    if (element instanceof HTMLInputElement && element.type === "radio") {
      kind = "radio label row";
      box = element.closest("label") ?? element;
    } else if (element.tagName === "INPUT") {
      kind = "input";
    } else if (element.tagName === "SUMMARY") {
      kind = "other";
    } else if (element.matches("header button[aria-controls]")) {
      kind = "settings button";
    }
    const name = (element.getAttribute("aria-label") ?? box.textContent ?? "").trim() || element.id || element.tagName.toLowerCase();
    const drawn = box.getClientRects().length > 0 && getComputedStyle(box).visibility !== "hidden";
    return { kind, name, height: box.getBoundingClientRect().height, drawn };
  }));
}

// The targets lower than the least height, each with its page, language, width, kind, name and height.
function lowTargets(found: readonly Target[], where: string): string[] {
  return found
    .filter((target) => target.drawn && target.kind !== "other" && target.height < MIN_TARGET)
    .map((target) => `${where}: ${target.kind} "${target.name}" ${target.height.toFixed(1)} px`);
}

// The top bar measures of the page: its height, and while the search is drawn its width and the vertical centres of
// its icon and its input.
async function topBar(page: Page): Promise<{ bar: number; search: { width: number; icon: number; input: number } | null }> {
  return page.evaluate(() => {
    const bar = document.querySelector("header")?.getBoundingClientRect().height ?? 0;
    const form = document.querySelector("header form[role=\"search\"]");
    const input = form?.querySelector("input");
    const icon = form?.querySelector("svg");
    if (form === null || form === undefined || input === null || input === undefined || icon === null || icon === undefined
        || form.getClientRects().length === 0) {
      return { bar, search: null };
    }
    const inputBox = input.getBoundingClientRect();
    const iconBox = icon.getBoundingClientRect();
    return {
      bar,
      search: {
        width: form.getBoundingClientRect().width,
        icon: iconBox.top + iconBox.height / 2,
        input: inputBox.top + inputBox.height / 2,
      },
    };
  });
}

// The settings panel and its button, as drawn once the panel is open.
async function settingsPanel(page: Page): Promise<{ left: number; right: number; width: number; buttonRight: number; viewport: number }> {
  return page.evaluate(() => {
    const button = document.querySelector("header button[aria-controls]");
    const panel = document.getElementById(button?.getAttribute("aria-controls") ?? "");
    const box = panel?.getBoundingClientRect();
    return {
      left: box?.left ?? -1,
      right: box?.right ?? -1,
      width: box?.width ?? -1,
      buttonRight: button?.getBoundingClientRect().right ?? -1,
      viewport: document.documentElement.clientWidth,
    };
  });
}

async function openSettings(page: Page): Promise<void> {
  const button = page.locator("header button[aria-controls]");
  await button.click();
  await expect(button).toHaveAttribute("aria-expanded", "true");
}

async function visit(page: Page, path: string, language: Language): Promise<void> {
  if (path === ERROR_PATH) {
    await gotoErrorPage(page, path, ERROR_HEADING[language]);
  } else {
    await gotoLoaded(page, path);
  }
}

for (const width of WIDTHS) {
  test.describe(width.name, () => {
    test.use(width.use);

    for (const language of LANGUAGES) {
      test(`inputs and main buttons are at least 44 px high; the top bar keeps its measures and the settings panel its place, ${language}`, async ({ page, baseURL }) => {
        test.setTimeout(120000);
        await page.context().addCookies([{ name: "credit09-lang", value: language, url: baseURL ?? "" }]);
        const problems: string[] = [];
        for (const path of PAGES) {
          await visit(page, path, language);
          if (width.width === 390) {
            expect(await phoneWidthProblems(page), path).toEqual([]);
          }
          if (path === PROFILE_PATH) {
            await openSettings(page);
          }
          const where = `${path} ${language} ${width.width}`;
          const found = await targets(page);
          problems.push(...lowTargets(found, where));
          const notDrawn = found.filter((target) => !target.drawn).map((target) => `${target.kind} "${target.name}"`);
          if (notDrawn.length > 0) {
            test.info().annotations.push({ type: "not drawn", description: `${where}: ${notDrawn.join("; ")}` });
          }
          const other = found.filter((target) => target.drawn && target.kind === "other")
            .map((target) => `"${target.name}" ${target.height.toFixed(1)} px`);
          if (other.length > 0) {
            test.info().annotations.push({ type: "other targets", description: `${where}: ${other.join("; ")}` });
          }
          if (path === PROFILE_PATH) {
            const bar = await topBar(page);
            const measures = `${language} ${width.width}: top bar ${bar.bar.toFixed(1)} px; `
              + (bar.search === null
                ? "search not drawn"
                : `search ${bar.search.width.toFixed(1)} px wide; icon centre ${bar.search.icon.toFixed(1)} px, input centre ${bar.search.input.toFixed(1)} px`);
            if (bar.bar < MIN_BAR) {
              problems.push(measures);
            }
            if (bar.search !== null && (bar.search.width > MAX_SEARCH || Math.abs(bar.search.icon - bar.search.input) > TOLERANCE)) {
              problems.push(measures);
            }
            const panel = await settingsPanel(page);
            const placed = width.width >= 820
              ? Math.abs(panel.width - PANEL_WIDTH) <= TOLERANCE && Math.abs(panel.right - panel.buttonRight) <= TOLERANCE
              : Math.abs(panel.left - PHONE_GUTTER) <= TOLERANCE && Math.abs(panel.right - (panel.viewport - PHONE_GUTTER)) <= TOLERANCE;
            if (!placed) {
              problems.push(`${language} ${width.width}: panel ${panel.left.toFixed(1)}–${panel.right.toFixed(1)} px, ${panel.width.toFixed(1)} px wide`);
            }
          }
        }
        expect(problems).toEqual([]);
      });
    }
  });
}

test.describe("desktop 1440 × 900, planted control", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("planted control: a main button set to 40 px is caught", async ({ page, baseURL }) => {
    await page.context().addCookies([{ name: "credit09-lang", value: "vi", url: baseURL ?? "" }]);
    await gotoLoaded(page, PROFILE_PATH);
    const where = `${PROFILE_PATH} vi 1440`;
    const named = (found: readonly string[]) => found.filter((problem) => problem.includes(`"${RUN.vi}"`));
    expect(named(lowTargets(await targets(page), where))).toEqual([]);
    await page.getByRole("button", { name: RUN.vi }).evaluate((element) => {
      (element as HTMLElement).style.height = "40px";
      (element as HTMLElement).style.minHeight = "40px";
    });
    expect(named(lowTargets(await targets(page), where))).toEqual([`${where}: main button "${RUN.vi}" 40.0 px`]);
  });
});
