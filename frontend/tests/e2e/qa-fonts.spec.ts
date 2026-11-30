import { expect, type Page, test } from "@playwright/test";

// The font check: the three families of the design system load from the app's own files (no font request leaves the
// app's origin), each has a loaded face on a profile page, and a Vietnamese sample is ready to render in each.

test.skip(process.env["CREDIT09_FIXTURE_MODE"] === "off", "runs on the fixtures only");

const FAMILIES: readonly string[] = ["Source Serif 4", "IBM Plex Sans", "IBM Plex Mono"];
const SAMPLE = "Thẩm định tín dụng mô phỏng · Bậc rủi ro · Hạn mức · Đổi bậc · Khoảng thường gặp";

// For each family: whether a face of it has loaded, and whether the sample is ready to render in it.
async function familyStates(page: Page, families: readonly string[]): Promise<Array<{ family: string; loaded: boolean; ready: boolean }>> {
  return page.evaluate(async ({ names, sample }) => {
    await document.fonts.ready;
    return Promise.all(names.map(async (family) => {
      await document.fonts.load(`16px "${family}"`, sample);
      const loaded = Array.from(document.fonts).some((face) => face.family.replace(/"/g, "") === family && face.status === "loaded");
      return { family, loaded, ready: document.fonts.check(`16px "${family}"`, sample) };
    }));
  }, { names: families, sample: SAMPLE });
}

test("the three families load from the app's own files and are ready for a Vietnamese sample", async ({ page, baseURL }) => {
  const fontRequests: string[] = [];
  page.on("request", (request) => {
    if (request.resourceType() === "font") {
      fontRequests.push(request.url());
    }
  });
  await page.goto("/ho-so/mh-01");
  const states = await familyStates(page, FAMILIES);
  const problems: string[] = [];
  for (const state of states) {
    if (!state.loaded) {
      problems.push(`${state.family}: no face loaded`);
    }
    if (!state.ready) {
      problems.push(`${state.family}: the Vietnamese sample is not ready to render`);
    }
  }
  const origin = new URL(baseURL ?? "http://127.0.0.1:3000").origin;
  if (fontRequests.length === 0) {
    problems.push("no font file was requested");
  }
  for (const url of fontRequests) {
    if (new URL(url).origin !== origin) {
      problems.push("a font request left the app's origin");
    }
  }
  expect(problems).toEqual([]);
});

test("planted control: a family with no face is reported as not loaded", async ({ page }) => {
  await page.goto("/ho-so/mh-01");
  const states = await familyStates(page, ["Phông Không Có Minh Hoạ"]);
  expect(states.map((state) => state.loaded)).toEqual([false]);
});
