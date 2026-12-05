// The values the end-to-end specs type into the What-if inputs before a run, by page (the last segment of the page
// path), and the default set every other page gets. Each entry names its input by position, the field it edits, the
// value it stands for and its text in the grammar of each page language. The values are chosen against the ranges of
// fixtures/rules.json and the profile fixtures, so that every warning of the answer a page is served holds for what is
// typed there; the unit coherence test reads the same entries. The module imports nothing, so both test runners load it.

export interface TypedEntry {
  readonly input: number;
  readonly field: string;
  readonly value: number;
  readonly vi: string;
  readonly en: string;
}

// The income, inside its warning range.
export const DEFAULT_TYPED: readonly TypedEntry[] = [
  { input: 0, field: "truong_thu_nhap_mh", value: 200_000, vi: "200.000", en: "200,000" },
];

export const TYPED_SCENARIOS: Readonly<Record<string, readonly TypedEntry[]>> = {
  // Each field above its warning range and inside its hard range; the instalment above the profile's comparison value.
  "mh-02": [
    { input: 0, field: "truong_thu_nhap_mh", value: 5_250_000, vi: "5.250.000", en: "5,250,000" },
    { input: 1, field: "truong_khoan_tra_mh", value: 285_000, vi: "285.000", en: "285,000" },
  ],
  // The instalment only, above the profile's own and not above its comparison value, inside its warning range; the
  // income stays empty, so neither side has an income.
  "kb-khong-han-muc": [
    { input: 1, field: "truong_khoan_tra_mh", value: 23_150, vi: "23.150", en: "23,150" },
  ],
};

// The page a path names: its last segment, without a query or a fragment.
export function pageOf(path: string): string {
  const segment = path.split(/[?#]/)[0]?.split("/").pop() ?? "";
  return decodeURIComponent(segment);
}

// The entries typed on a page.
export function typedFor(page: string): readonly TypedEntry[] {
  return (Object.hasOwn(TYPED_SCENARIOS, page) ? TYPED_SCENARIOS[page] : undefined) ?? DEFAULT_TYPED;
}
