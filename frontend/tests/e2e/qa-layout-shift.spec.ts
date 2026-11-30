import { expect, type Page, test } from "@playwright/test";

// No layout shift between the loading state and the loaded profile page: the ledger box, the main grid and its two
// panels keep their left edge, top edge and width within 1 px.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

test.use({ viewport: { width: 1440, height: 900 } });

// Screen texts, written here by hand (never read from the copy module).
const LOADING_SENTENCE = "Đang tải kết quả hồ sơ…";
const EXPLANATION_HEADING = "Vì sao có kết quả này";
const SCORE_LABEL = "Điểm tín dụng mô phỏng";

interface Box {
  readonly name: string;
  readonly left: number;
  readonly top: number;
  readonly width: number;
}

// The boxes compared: the ledger (its frame while loading, the ledger section once loaded), the main grid and its
// first two panels.
async function boxes(page: Page, ledgerSelector: string): Promise<Box[]> {
  return page.evaluate((ledger) => {
    const read = (name: string, element: Element | null): { name: string; left: number; top: number; width: number } => {
      const rect = element === null ? { left: -1, top: -1, width: -1 } : element.getBoundingClientRect();
      return { name, left: rect.left + window.scrollX, top: rect.top + window.scrollY, width: rect.width };
    };
    const grid = document.querySelector(".main-grid");
    return [
      read("ledger", document.querySelector(ledger)),
      read("main grid", grid),
      read("first panel", grid?.children[0] ?? null),
      read("second panel", grid?.children[1] ?? null),
    ];
  }, ledgerSelector);
}

export function shifts(before: readonly Box[], after: readonly Box[]): string[] {
  const problems: string[] = [];
  for (const box of before) {
    const other = after.find((item) => item.name === box.name);
    if (other === undefined || box.width < 0 || other.width < 0) {
      problems.push(`${box.name}: missing in one of the two states`);
      continue;
    }
    for (const side of ["left", "top", "width"] as const) {
      if (Math.abs(box[side] - other[side]) > 1) {
        problems.push(`${box.name}: ${side} moves by ${Math.round(Math.abs(box[side] - other[side]))} px`);
      }
    }
  }
  return problems;
}

test("the boxes of the loading state are the boxes of the loaded profile page", async ({ page }) => {
  await page.goto("/ho-so/kb-dang-tai", { waitUntil: "commit" });
  await page.getByText(LOADING_SENTENCE).first().waitFor({ state: "visible" });
  const loading = await boxes(page, ".ledger-grid");
  await page.getByRole("heading", { name: EXPLANATION_HEADING }).waitFor({ state: "visible", timeout: 30000 });
  const loaded = await boxes(page, `section[aria-label="${SCORE_LABEL}"]`);
  expect(shifts(loading, loaded)).toEqual([]);
});

test("planted control: a box moved by 10 px is caught", () => {
  const before: Box[] = [{ name: "ledger", left: 28, top: 120, width: 1264 }];
  expect(shifts(before, before)).toEqual([]);
  expect(shifts(before, [{ name: "ledger", left: 28, top: 130, width: 1264 }])).toEqual(["ledger: top moves by 10 px"]);
});
