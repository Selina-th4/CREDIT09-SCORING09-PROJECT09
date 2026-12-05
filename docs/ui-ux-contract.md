# CREDIT09 UI/UX contract, version 10

**Status:** final text for commit (final-01) of `docs/ui-ux-contract.md`, version 10, built at 15:28 on 2026-12-05 (time from `date`) in turn 15E of the session "Phase 9 Step 9.3" (STEP 9.3 Pha 4) by one script from draft 01 `ui-ux-contract-v10-draft-01.md` (e263a7274db85044d28339d3eb6a3580c3057df33396dba8eec0a22127feaa22) with only this status line made final and amendment A-1 (line 465: "the widest value inside each editable field's hard range"). Draft 01 was built from version 9 at HEAD 3dd8ed30456fd42889cb0fd07fe69c2ffe91b459 (a1a3408a262698ef049e8ce62109478cc1d7cb3349122b9dce36dbf9ea3bebcf, row OD-P9-12) with only the changes the Owner's words of 02:02 on 2026-12-05 (`owner-words-p93-fit-c-0202.txt` (d66c32d980af2a5b63bd60d6b669b2f2b9f7abe57218afaf33b1a103422261db)) and of 14:39 on 2026-12-05 (`owner-words-p93-dir2-1439.txt` (a70b4c07cca3e28ea1649b83d1c4d844df8512e5caf10ed5f70669bdd637d9a3)) name: section 12, the two-line rows of the two result tables taken out of the phone line and set by the width of the What-if result area, with the thresholds 568 px and 663 px; the side-by-side break of the two panels stays at 1100 px. Approved as draft 01 with amendments A-1 to A-4 by the Owner's words of 15:17 on 2026-12-05 (`owner-words-p93-pkg-1517.txt` (d1d68a0dd9b5d87f30796fc5ce9fb0d9f944187319986083a8bcfd476bdf2ea8)) and by row OD-P9-13; committed by the Owner with that row in the docs commit C-10, before the code of the fit. Every figure of a mockup or fixture is invented and marked "Dữ liệu minh hoạ"; no value of the data or of the locked entry appears here. File texts are in English; Vietnamese screen texts are quoted in Vietnamese and English screen texts in English.

Short names: "API" = `docs/api-contract.md` version 3; "protocol" = the PHASE 9 protocol version 3.

## 1. Users, tasks, reading order

| User | Task | First on screen |
|---|---|---|
| Credit risk officer | read the simulated result of one profile | score, grade, limit and the main reasons, without scrolling at desktop width |
| Credit risk officer | understand why | the reasons in business words and the waterfall in score points |
| Credit risk officer | try a What-if on the editable fields | base value, new value, the ranges before typing, before/after side by side |
| Thesis committee | judge the demo | "mô phỏng" everywhere, one number format, no technical leakage |

Reading order: verdict → reasons → explanation → What-if (direction A with B's waterfall and range rail, Owner 16:59 on 2026-11-26).

## 2. Design system

### 2.1 Colour tokens (light / dark)

| Token | Role | Light | Dark |
|---|---|---|---|
| `--bg` | page | #F3F5F4 | #0C1413 |
| `--surface` | ledger, panels | #FFFFFF | #13201E |
| `--sunk` | field groups | #EBEFED | #0F1A19 |
| `--ink` | main text | #13201F | #E5EEEB |
| `--muted` | secondary text | #4F5E5B | #9DB0AC |
| `--rule` | decorative dividers | #D3DBD8 | #28403C |
| `--field-line` | input and chip borders | #778783 | #6E8480 |
| `--accent` | actions, focus, grade, total bar | #0D5853 | #62C7BC |
| `--accent-ink` | text on accent | #FFFFFF | #06211E |
| `--accent-soft` | accent tint | #DCEBE9 | #16332F |
| `--brass`, `--brass-bg` | "Mô phỏng" badge, statement rule | #8A5D14, #F6EBD6 | #E0B061, #2E2412 |
| `--up`, `--up-bg` | lowers risk | #1B6A40, #E2F1E8 | #74D39C, #12301F |
| `--down`, `--down-bg` | raises risk, refusals | #A2342A, #F8E4E1 | #F29185, #3A1A16 |
| `--zone` | start bar, rail track (decorative) | #B7C4C0 | #36504B |
| `--warn`, `--warn-bg` | warning text and fill; the warned input border uses `--warn` | #6F4500, #FFF3D6 | #F5CD7A, #302410 |

Theme: follows the system setting, with a choice in the settings menu (section 3.1) that sets `data-theme` on the root; both themes defined for every token. The theme choice is kept in browser storage under the same key as before (section 14).

### 2.2 Contrast pairs

Ratios of draft 01 are hand computations of brief 02 section 10.3; every pair below, both themes, is computed by the unit test of protocol section 8 from the tokens file and must meet its need. In version 3 the light cell of field-line on surface and the rows warn on surface, down on down-bg, down on sunk and field-line on sunk hold the ratios of `p91-contrast-ratios-01.txt` (44bfc89ddc1ae1feb89732969dc3072b2d877ab45ead93d1d8c28e53c3385bc9), rounded down to one decimal.

| Pair | Need | Light (brief 02) | Dark (brief 02) |
|---|---|---|---|
| ink on surface | 4.5 | 16.7 | 14.2 |
| ink on bg | 4.5 | 15.3 | 15.8 |
| muted on surface | 4.5 | 6.8 | 7.4 |
| muted on sunk | 4.5 | 5.9 | 7.8 |
| accent-ink on accent | 4.5 | 8.3 | 8.4 |
| accent on surface (focus ring, grade) | 3 | 8.3 | 8.3 |
| brass on brass-bg | 4.5 | 4.9 | 7.7 |
| up on surface | 4.5 | 6.6 | 9.2 |
| down on surface | 4.5 | 6.9 | 7.3 |
| warn on warn-bg | 4.5 | 7.5 | 10.0 |
| field-line on surface (input border) | 3 | 3.7 | 4.2 |
| warn on surface (warned input border) | 3 | 8.3 | 11.0 |
| down on down-bg (refusal text on its fill) | 4.5 | 5.6 | 6.8 |
| down on sunk (error text in a field group) | 4.5 | 5.9 | 7.7 |
| field-line on sunk (input border in a field group) | 3 | 3.2 | 4.4 |
| warn on sunk (warning text and warned input border in a field group) | 4.5 | measured by the contrast test | measured by the contrast test |
| muted bar at reduced opacity on surface ("others" bar) | 3, or decorative with its value in text | [UNVERIFIED] | [UNVERIFIED] |
| zone on surface | decorative, values in text | 1.8 | [UNVERIFIED] |

### 2.3 Type, spacing, shape

- Fonts, local files with Vietnamese glyphs (cell P9-4): Source Serif 4 (verdict figures, headings, grade code), IBM Plex Sans (text), IBM Plex Mono (tabular figures, ranges).
- Type scale (px): 11 small marks · 12–12.5 badges, hints · 13–13.5 secondary, tables, notices · 14 lede · 15 body · 16 inputs · 18 grade name · 20 panel headings · 28 page title · 34 grade code · `clamp(44px, 8vw, 64px)` verdict figures.
- Spacing on a 4 px base: 4, 8, 12, 16, 24, 28; page gutter 28 px desktop, 16 px phone. Also in the scale: 2 (hairline gaps between a heading and its hint, and between the rows of a stacked waterfall row) and the padding measures of section 12: 18 (phone ledger cell), 22 (ledger and panel padding), 26 (ledger cell padding). Also in the scale, in `em` of the verdict figure size so that it grows with the figure: the ledger figure room, a block padding of 0.25em on each ledger figure and the same room (`--text-verdict` × 0.25) above the grade content, so the serif glyphs and the marks above the letters stay inside their box and the contents of the three cells start level. No other spacing value.
- Radius: 2 small marks (waterfall bars, grade steps, the rail track), 8 controls, 10 field groups and notices, 12 grade chip, 14 ledger and panels, 999 chips and badges, and 50 % for a circle (the radio of section 3.1 and its dot). No other radius value.
- Shadow: one token `--shadow-raised`, used by the ledger and the settings panel only: light `0 1px 2px rgba(19, 32, 31, 0.08), 0 8px 24px -12px rgba(19, 32, 31, 0.28)`; dark `0 1px 2px rgba(0, 0, 0, 0.40), 0 8px 24px -12px rgba(0, 0, 0, 0.60)` (values proposed; the shadow is decorative and carries no meaning).

## 3. Components

Top bar (brand, search, source line, settings menu) · settings menu (language, theme) · verdict ledger (three cells: label + badge, serif figure + unit, caption) · grade chip with the step scale · "Mô phỏng" badge · "Dữ liệu minh hoạ" badge · reason row (direction words, label, caption, signed points) · waterfall (grid lines, bar rows, sum row, "Cách đọc" disclosure) · What-if field group (label, base value, input, range rail, range text, error line) · comparison line · primary button with a busy state · notice (warning, refusal, info) · before/after table · reason-change chips (added, removed, kept) · edited-field points table · statement · skeleton · full-page message · own not-found page · own error boundary · footer statement.

Each component takes API fields as props, formats them only through the formatting module, and places bars, markers and colour classes only through the placement module (protocol section 5).

### 3.1 Settings menu

| Item | Rule |
|---|---|
| place | the right end of the top bar, in place of the former theme toggle |
| control | one button with a gear icon and the visible word "Cài đặt" / "Settings"; `aria-expanded`, `aria-controls` the panel (disclosure pattern, not `role="menu"`) |
| panel | below the button; at 820 px and wider aligned right, about 260 px wide; below 820 px the full width of the bar between the two gutters (its left and right edges at the gutters, never a narrower panel aligned right); `--surface`, the panel radius and the shadow `--shadow-raised` |
| radios | drawn with the tokens, never the browser's default control (quality bar 2): a 16 px circle with a 1 px `--field-line` border on `--surface`; checked: an `--accent` border and a centred `--accent` dot; the label beside it in `--ink`; the focus ring of section 11 on the focused radio |
| content | fieldset "Ngôn ngữ" / "Language": two radios "Tiếng Việt" (`lang="vi"`) and "English" (`lang="en"`), each written in its own language in both page languages; fieldset "Giao diện" / "Theme": two radios "Sáng" / "Light" and "Tối" / "Dark", the checked one the stored choice, or the system setting when none is stored |
| keyboard | Tab reaches the button; Enter or Space opens; Tab moves into the radio groups, arrow keys change the choice; Escape closes and returns focus to the button; a click outside or Tab out of the panel closes it |
| screen reader | the button's name is its visible word; each fieldset has its legend; a language change renders the page again in the new language and sets `<html lang>` |
| top bar below 1100 px | the source line on its own second row, as below 820 px |

### 3.2 Language

- Vietnamese is the default; English is chosen in the settings menu. Every screen text of this contract exists in both languages: the Vietnamese text as quoted in sections 4 to 10, the English text in sections 5, 5.1, 9.9 and 9.10.
- The choice is kept in the cookie `credit09-lang` (`vi` or `en`, `Path=/`, one year, `SameSite=Lax`), written by the settings menu in the browser, read on the server on every request; any other value, or none, means Vietnamese. `<html lang>` takes the chosen value; the first paint is in the chosen language.
- After a change the page is refreshed by the router; the typed What-if values stay.
- The address paths are the same in both languages (`/ho-so/…`, `?kich-ban=`); no language prefix.

## 4. Screens

| Screen | Data (API section 3) | Content |
|---|---|---|
| S1 Tra cứu hồ sơ | `/applications` | list of the demo profiles with `display_name`; a search box "Mã hồ sơ" accepting an identifier; empty, empty-list and not-found states |
| S2 Kết quả hồ sơ | `/applications/{id}`, `/applications/{id}/assessment` | ledger, reasons, waterfall, What-if panel |
| S3 Thử kịch bản giả định (panel of S2; full width below 1100 px) | `/whatif/rules`, `/applications/{id}`, POST `/applications/{id}/whatif` | one field group per `editable_fields[]` entry, the comparison lines, the result |

Product name: "CREDIT09 · Thẩm định tín dụng mô phỏng" ("CREDIT09 · Simulated credit assessment" on English pages). Source line in the top bar (protocol section 3): "Nguồn: dữ liệu minh hoạ cố định" ("Source: fixed illustrative data") in fixture mode, "Nguồn: dịch vụ chấm điểm cục bộ" ("Source: local scoring service") when a service is called; it never shows a URL, a host or a port. English screen names: S1 "Profile lookup", S2 "Profile result", S3 "Try a what-if scenario".

## 5. Labels on screen

| Concept | API field | Screen text (Vietnamese) | Screen text (English) |
|---|---|---|---|
| score | `shown_score` | "Điểm tín dụng mô phỏng" | "Simulated credit score" |
| grade | `grade_info.name_vi`, `grade_info.code` | "Bậc rủi ro" | "Risk grade" |
| limit | `limit` | "Hạn mức mô phỏng" | "Simulated limit" |
| reasons | `reason_codes[]` | "Lý do chính" | "Main reasons" |
| factor label | Vietnamese: `label_vi_short` in the reason list, the waterfall and the chips; `label_vi` as the full text under it in the reason list and the field group (API section 12); English: `label_en` in every place, no second line | from the API only | from the API only |
| start of the waterfall | `start_points` | "Điểm khởi đầu" | "Base points" |
| others bar | `other_points` | "Các yếu tố còn lại (gộp)" | "Other factors (combined)" |
| total | `shown_score` | "Điểm mô phỏng" | "Simulated score" |
| What-if | — | "Thử kịch bản giả định" | "Try a what-if scenario" |
| editable fields | Vietnamese: `editable_fields[].label_vi_short` (full text `label_vi`); English: `editable_fields[].label_en` | from the API only; no period word | from the API only; no period word |
| comparison line | the `fields[]` entry with `editable` false whose `name` equals a `cross_field_rules[].base_field`; `label_vi_short` (English: `label_en`) | label from the API, caption "chỉ để đối chiếu" | label from the API, caption "for comparison only" |
| common range | `warning_range` | "Khoảng thường gặp" | "Common range" |
| accepted range | `hard_range` | "Khoảng hệ thống chấp nhận" | "Accepted range" |
| direction `raises risk` | `reason_codes[].direction` | "Làm tăng rủi ro", words first, a filled marker in `--down`, no arrow | "Raises risk", the same marker |
| direction `lowers risk` | same | "Làm giảm rủi ro", words first, a filled marker in `--up`, no arrow | "Lowers risk", the same marker |
| direction `no effect` | same | "Không ảnh hưởng", a hollow marker in `--muted` | "No effect", the same marker |
| grade changed | `difference.grade_changed` | "Đổi bậc" / "Không đổi bậc" | "Grade changed" / "Grade unchanged" |

No field name is written in the interface code or copy; every name, label and comparison line comes from `/whatif/rules` and `/applications/{id}` (API section 12; protocol test T-7). Only the `fields[]` entries that are a cross-field base field are shown as comparison lines. `label_mark` is never shown, in either language (section 14). A profile's `display_name` is shown as served in both languages (it is served in Vietnamese only).

### 5.1 Grade names

Vietnamese pages show `grade_info.name_vi`. English pages look the name up by the served `grade_info.code` in this table (row OD-P9-7, Q2); a code outside the table shows the code alone, no name. Rank and count still come from `grade_info`.

| Grade code | Vietnamese name (`docs/business-labels-vi.md` section 2) | English name | Source |
|---|---|---|---|
| G7 | Rủi ro rất thấp | Very low risk | Owner 22:39 |
| G6 | Rủi ro thấp | Low risk | Owner 22:39 |
| G5 | Rủi ro khá thấp | Fairly low risk | Owner 22:39 |
| G4 | Rủi ro trung bình | Medium risk | Owner 22:39 |
| G3 | Rủi ro khá cao | Fairly high risk | Owner 22:39 |
| G2 | Rủi ro cao | High risk | Owner 22:39 |
| G1 | Rủi ro rất cao | Very high risk | Owner 22:39 |

## 6. Screen rules

Every quoted text of this section is the Vietnamese text; on English pages the text of the same place in sections 5, 9.9 and 9.10 is shown, and every `label_vi_short` or `label_vi` named here is `label_en` (section 5).

- **Ledger.** Score cell: `shown_score` printed by the unit-count rule of section 7.1 with its `decimals` fraction digits; "≈" before it when `approximate`; the ledger clipped sentence under it when `clipped`. Grade cell: chip with `grade_info.code`, name `grade_info.name_vi`, and a step scale of `grade_info.count` steps with step `grade_info.rank` active, rank 1 the best grade (API 6.4; the grade table of `docs/business-labels-vi.md`); the scale carries no end words and is `aria-hidden`, the name carries the meaning. Limit cell: `limit` with all its served digits, or the ledger limit sentence when `limit_excluded`. The "Mô phỏng" badge beside the score and the limit is unconditional (section 10).
- **Reasons.** `reason_codes[]` in the API's order, each with `label_vi_short`, its direction words and signed points "+N điểm" / "−N điểm".
- **Waterfall.** Rows in this order: "Điểm khởi đầu" (`start_points`); each `reason_codes[]` in API order; "Các yếu tố còn lại (gộp)" (`other_points`, no row when null); sum row "Điểm mô phỏng" printing `shown_score`. No row for an editable field: `other_points` is the score less the start points and the points of the reason codes (`src/scoring/score.py`, `shown_lines`), so it already holds the points of every editable field that is not a reason code, and a separate row would count them twice; the points of each edited field are shown in the What-if result (the edited-field points table). Each row prints its value as text. The axis shows grid lines only, **no tick number**; every value stays in the text of its row (Owner decision R90-1 (a)). Bars and their colour class come from the placement module: positive, negative, zero (neutral). Note under the chart: "Đây là giải thích của mô hình, không phải nguyên nhân." Hint: "Tổng các thanh có thể lệch nhẹ so với điểm mô phỏng do làm tròn." When `clipped`: no sum bar is drawn against the running bars, and the note "Điểm hiển thị đã chạm giới hạn thang điểm nên không bằng tổng các thanh." is shown.
- **Waterfall columns.** Every row of the chart, the start row and the sum row included, uses one shared column template: label, track and one value column of the same width in every row, wide enough for the longest value of the chart, in the ratio of section 12; so the grid lines and the bar ends line up from row to row and each bar starts where the previous one stops. At phone width every row keeps the label and value on one line and the track below, with the same track width in every row.
- **What-if fields.** One field group per `editable_fields[]` entry, in its order: label, base value from `fields[].value` ("Chưa có trong hồ sơ" when null), an empty input (`inputmode="decimal"`, 16 px) with the base value beside it, the range rail (track = `hard_range`, shaded = `warning_range`, markers for base and new value, `aria-hidden`), and the range text "Khoảng thường gặp: {a} – {b} · Khoảng hệ thống chấp nhận: {c} – {d}" from `/whatif/rules`. A field with `levels` not null is shown read-only (version 1 renders numeric inputs only).
- **Request composition (Owner decision R90-5 (a)).** Inputs start empty. Only an input the officer typed in is sent, in the order of `editable_fields`; an input cleared after typing counts as not typed. With nothing typed the request is an empty list, and the API answers `no-change`. No client-side check (protocol section 4 rule 3). Button "Chạy kịch bản", busy while a request is pending, no second send.
- **Comparison lines.** Each `fields[]` entry with `editable` false whose `name` equals a `cross_field_rules[].base_field`: label `label_vi_short`, value with all served digits, caption "chỉ để đối chiếu".
- **Result.** Before/after table: score (both sides by the unit-count rule of section 7.1 with `decimals`, "≈" and the per-side clipped sentence where they apply), grade (name and code), limit (all served digits, or "—" with the limit sentence), change column from `shown_score_change`, `grade_changed`, `limit_change`. Reason-change chips "Mới xuất hiện" / "Không còn" / "Giữ nguyên" from `difference.reason_codes`; a chip's label is the `label_vi_short` of the same `feature` in `difference.scenario.reason_codes` (added, kept) or `difference.base.reason_codes` (removed). Edited-field points table from `edited_field_points` (base, scenario, change), rows in the order of `editable_fields`. The value sent for each edited field is shown back, formatted, as the scenario value. The What-if statement is always visible.
- **Placing codes.** A refusal or warning whose `field` equals an `editable_fields[].name` goes under that input; any other goes into the notice, in the API's order; a system-fault code in the list shows the system-fault sentence once, in its place in the order. A record whose label cannot be found uses the sentence variant without the field name. After a refusal the typed values are kept and focus moves to the notice.

## 7. Numbers and input

### 7.1 Digits (Owner decisions R90-3 and F-1 (b))

| Field class | Digits shown |
|---|---|
| `shown_score`, `shown_score_change`, every point (`reason_codes[].points`, `start_points`, `other_points`, `editable_points[].points`) and each part of `edited_field_points` (`base`, `scenario`, `change`) | an integer count of units of 10^-`decimals` (API version 3 section 6.4; the engine rounds each to its unit count): its digits printed with the decimal point placed `decimals` digits from the right, a text operation with no arithmetic (Owner decision F-1 (b)) |
| every other number (`limit`, `limit_change`, amounts, base values, range ends) | all the digits the API serves, no rounding by the interface (Owner decisions F-2 (a) and F-3 (a)) |

- The formatter always sets its fraction-digit options explicitly; it never relies on a default.
- Zero and negative zero print as "0", with no sign. Other changes are always signed, with the true minus "−".
- Separators of the page language (row OD-P9-7, Q3): Vietnamese (vi-VN) "." for thousands, "," for decimals; English "," for thousands, "." for decimals. Only the separator characters differ; the digits, the sign, "≈", "—" and the range dash " – " are the same in both languages.
- Points carry "điểm" in Vietnamese; in English "pts" after a row or table value and "points" after the ledger figure (open point P93-n; no singular or plural choice by value).
- Amounts carry the unit "ĐVT" with the footnote "ĐVT: đơn vị tiền của bộ dữ liệu gốc, không quy đổi."; on English pages "CU" with the footnote "CU: the currency unit of the source data, not converted." (Owner 22:39; the Owner's currency decision of 21:48: no currency name, no conversion).
- Invented examples: "1.234,5 ĐVT" / "1,234.5 CU"; "+55 điểm" / "+55 pts"; "−0,05 điểm" / "−0.05 pts".
- No period word on income or annuity. No date or time on screen (the API serves none).
- Never truncated; long labels wrap.
- A figure and its unit stay together on one line, and each range ("{a} – {b}") stays together on one line: a line may break between words, between a figure with its unit and the next text, or between the two ranges of a range text, never inside a figure, between a figure and its unit, or inside a range. A figure wider than its column grows the column or moves the whole figure to the next line; it is never split (quality bar 3). At phone width each range of a range text starts its own line.
- Ledger figures below 820 px (cells stacked): a figure wider than its cell scrolls horizontally inside the cell, whole and with its unit, never split and never clipped; the page itself never scrolls horizontally; a figure that fits its cell does not scroll and keeps its size. At 820 px and wider the rule above stays: the cell grows to the figure or the cell wraps whole to the next row.
- Signs in the waterfall: every contribution row (each reason, the others row) prints its points signed, "+" or the true minus, zero as "0"; the start row and the sum row print their points unsigned.
- Unit of base and comparison values: the base value of an editable field and the value of a comparison line are printed as amounts with "ĐVT" / "CU". The API serves no unit or field kind for them; this holds for the two committed editable fields and their comparison field (income, annuity and credit amount) and is an assumption for a service whose editable fields are not amounts. The range text of a field prints its ends with no unit.
- The `decimals` of an assessment is its `decimals`; in a What-if result, `difference.base.decimals` for the base side, `difference.scenario.decimals` for the scenario side, and `difference.base.decimals` for `shown_score_change` and `edited_field_points` [INFERENCE: both sides are assessed with one cell set, so their `decimals` are equal].
- Placing the point: with `decimals` 0 the digits print as served; otherwise leading zeros are added until one digit stands before the point (the count 5 with `decimals` 2 prints "0,05", in English "0.05"); the sign of the count stays in front, with the true minus; a count of zero prints "0".
- Rounding read at STEP 9.1 Pha 0 (`p91-pha0-plan-draft-01.md`, approved at 17:48 on 2026-11-28): the engine rounds the score and every point to an integer unit count (`src/scoring/score.py`, `to_units` and `shown_lines`) and floors the limit to the limit unit (`src/scoring/limit.py`, `floor_to_unit`); base values and range ends are served as held; the API rounds nothing (`src/api/projections.py`).

### 7.2 Input grammar (one value, typed in a What-if field)

Vietnamese pages:

| Rule | Accepted form |
|---|---|
| sign | none, or one leading "-" or "−" |
| integer part | digits, with "." only as a group mark between groups of exactly three digits after the first group |
| decimal part | at most one ",", followed by at least one digit |
| other | no space inside, no exponent, no other character |

English pages (open point P93-o):

| Rule | Accepted form |
|---|---|
| sign | none, or one leading "-" or "−" |
| integer part | digits, with "," only as a group mark between groups of exactly three digits after the first group |
| decimal part | at most one ".", followed by at least one digit |
| other | no space inside, no exponent, no other character |

- Text inside the grammar of the page language is sent as the number it denotes; text outside it is sent as typed, and the API answers (`value-type-malformed` or another code).
- A value with "," as the only separator and three digits after it (for example a thousands habit of another locale) is read as a decimal by the Vietnamese grammar; a value with "." as the only separator and three digits after it is read as a decimal by the English grammar; the value sent is shown back in the result so the officer sees how it was read.
- Unit tests of each grammar from a hand-written table, ambiguous cases included (protocol section 5).

## 8. States (one list; protocol section 7 and gate P9-C2 refer to it)

The state is chosen by the HTTP status and the envelope `status` only; the sentence by the code; a code with no sentence of its own takes the sentence of its class, the class read from `/codes`; only a code absent from `/codes` takes the fallback (section 9.7). The sentences below are the Vietnamese ones; the English ones are in sections 9.9 and 9.10.

| ID | State | Trigger | Screen |
|---|---|---|---|
| ST-1 | Loading | a request pending | final layout kept, skeleton inside; "Đang tải kết quả hồ sơ…"; animation off under `prefers-reduced-motion` |
| ST-2 | Empty | no profile chosen | "Chưa có hồ sơ nào được chọn. Chọn một hồ sơ minh hoạ hoặc nhập mã hồ sơ." |
| ST-3 | Empty list | `/applications` with no entry | "Hiện chưa có hồ sơ nào để tra cứu." |
| ST-4 | Not found | 404, `application-not-found` | "Không tìm thấy hồ sơ có mã {mã}. Vui lòng kiểm tra lại mã." ({mã} the typed text, escaped) |
| ST-5 | Service unreachable | network error or timeout at the proxy | full-page "Không kết nối được tới dịch vụ chấm điểm. Vui lòng thử lại sau ít phút." + "Thử lại" |
| ST-6 | Service not ready | 503, `service-not-ready` | full-page "Dịch vụ chấm điểm đang khởi động hoặc chưa sẵn sàng. Vui lòng thử lại sau ít phút." + "Thử lại"; no start reason shown |
| ST-7 | Assessment refused | 422 on the assessment | ledger area: "Hệ thống không tính được kết quả mô phỏng cho hồ sơ này." What-if disabled: "Chưa thể thử kịch bản cho hồ sơ này." |
| ST-8 | What-if pending | POST pending | button busy, inputs kept, previous result dimmed |
| ST-9 | Evaluated | `evaluated`, no warning | result |
| ST-10 | Evaluated with warning | `evaluated` with warnings | result + one notice per warning (9.5); a warned input border `--warn` |
| ST-11 | Evaluated, no change | warning `no-change` | result greyed + the no-change sentence |
| ST-12 | Refused, input | `refused` with input codes | red notice "Chưa chạy được kịch bản. Vui lòng xem các lỗi dưới từng ô." and "Chưa có kết quả kịch bản"; each code placed by section 6 |
| ST-13 | Refused, evaluation | `refused` with evaluation codes and a side | the notice with the side sentence (9.2) |
| ST-14 | Partial failure | the result loaded and `/whatif/rules` failing | result shown; What-if panel "Chưa tải được quy tắc thử kịch bản. Vui lòng thử lại." + "Thử lại" |
| ST-15 | System fault | 400 `request-malformed`, 500 `internal-error`, 404 `path-not-found`, 405 `method-not-allowed`, a body that is not the envelope, an `api_version` other than `v1`, an envelope whose `simulated` is not true, a system-fault code | the system-fault sentence (9.3); no result shown; no reference (version 1 has none) |
| ST-16 | App path not found | an unknown path of the interface | own page, in the page language, same layout: "Không tìm thấy trang này." + link "Về trang tra cứu" |
| ST-17 | Render error | a component throws | own error boundary, same layout, the system-fault sentence, no detail |

The interface does not call `/health` in version 1; the not-ready state comes from the 503 of the business endpoints (protocol section 11).

## 9. Copy table (message key = code, API section 8)

`{field}` = the field's `label_vi_short` (English: `label_en`); `{base}` = the `label_vi_short` (English: `label_en`) of the `base_field` of the cross-field rule whose `code` equals the warning code; `{a}`, `{b}` = the ends from `range_codes` of `/whatif/rules`, formatted by section 7 in the page language; `{phía}` = "hồ sơ gốc" for side `base`, "kịch bản" for side `scenario` (English `{side}`: "the base profile", "the scenario"). Sections 9.1 to 9.8 hold the Vietnamese texts; sections 9.9 and 9.10 the English ones.

### 9.1 Input refusals the officer can meet

| Code | Sentence | Without a label |
|---|---|---|
| `value-below-hard-range` | "{field} thấp hơn mức nhỏ nhất hệ thống chấp nhận ({a}). Vui lòng kiểm tra lại số đã nhập." | "Giá trị thấp hơn mức nhỏ nhất hệ thống chấp nhận. Vui lòng kiểm tra lại số đã nhập." |
| `value-above-hard-range` | "{field} cao hơn mức lớn nhất hệ thống chấp nhận ({b}). Có thể đã nhập thừa chữ số; vui lòng kiểm tra lại." | "Giá trị cao hơn mức lớn nhất hệ thống chấp nhận. Vui lòng kiểm tra lại." |
| `value-sign-not-allowed` | "{field} phải lớn hơn 0." | "Giá trị phải lớn hơn 0." |
| `value-missing-not-allowed` | "Vui lòng nhập {field}. Ô này không được để trống." | "Vui lòng nhập giá trị. Ô này không được để trống." |
| `value-type-malformed` | "{field} phải là một số, chỉ gồm chữ số và dấu phân cách." | "Giá trị phải là một số, chỉ gồm chữ số và dấu phân cách." |
| `value-not-finite` | "{field} không phải là một số hợp lệ." | "Giá trị không phải là một số hợp lệ." |

### 9.2 Evaluation refusals (class `evaluation` in `/codes`)

| Code | Side set | Side null |
|---|---|---|
| `residual-above-tau`, side `scenario` | "Hệ thống không giải thích được đủ tin cậy cho kịch bản nên không hiển thị kết quả. Hãy thử một giá trị khác." | — |
| `residual-above-tau`, side `base` | "Hệ thống không giải thích được đủ tin cậy cho hồ sơ gốc nên không hiển thị kết quả. Hãy chọn hồ sơ khác." | "Hệ thống không giải thích được đủ tin cậy cho hồ sơ này nên không hiển thị kết quả." |
| `production-value-not-finite` | "Hệ thống không tính được kết quả cho {phía}. Hãy thử lại hoặc chọn hồ sơ khác." | "Hệ thống không tính được kết quả cho hồ sơ này. Hãy thử lại hoặc chọn hồ sơ khác." |
| any other code of class `evaluation` | "Hệ thống không tính được kết quả cho {phía} của hồ sơ này." | "Hệ thống không tính được kết quả cho hồ sơ này." |

### 9.3 System-fault codes (one sentence)

Classes `base row`, `base row, Development` and `API layer` other than `application-not-found` and `service-not-ready`, and the input codes `scenario-malformed`, `field-unknown`, `field-duplicated`, `field-not-a-predictor`, `field-not-editable`, `value-not-integer`, `level-not-allowed`: "Hệ thống đang gặp sự cố khi xử lý yêu cầu này. Vui lòng thử lại sau; nếu vẫn lỗi, báo cho người quản trị."
- Heading of ST-17 (the own error boundary, both error pages): "Đã xảy ra sự cố".

### 9.4 Service and profile codes

`application-not-found` → ST-4; `service-not-ready` and every code of class `start` → ST-6.

### 9.5 Warnings (class `warning`; the result is still shown)

| Code | Sentence | Without a label or side |
|---|---|---|
| `value-outside-warning-range` | "{field} nằm ngoài khoảng thường gặp ({a} – {b}). Kết quả vẫn được tính nhưng kém tin cậy hơn, vì mô hình ít gặp giá trị như vậy." | "Giá trị nằm ngoài khoảng thường gặp. Kết quả vẫn được tính nhưng kém tin cậy hơn." |
| any code equal to a `cross_field_rules[].code` | "{field} đang lớn hơn {base} của hồ sơ. Vui lòng kiểm tra lại; đây là cảnh báo, không phải từ chối." | "Có hai giá trị của hồ sơ cần kiểm tra lại; đây là cảnh báo, không phải từ chối." |
| `score-clipped` | "Điểm của {phía} đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn." | "Điểm đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn." |
| `limit-excluded` | "Không hiển thị hạn mức mô phỏng cho hồ sơ này, nên không có mức thay đổi hạn mức." | — |
| `no-change` | "Kịch bản không thay đổi giá trị nào so với hồ sơ gốc; kết quả giống hồ sơ gốc." | — |
| `value-beyond-model-clip` | "{field} nằm ngoài vùng mô hình đã học; kết quả kém tin cậy hơn." (not reachable, API 8.2) | "Giá trị nằm ngoài vùng mô hình đã học; kết quả kém tin cậy hơn." |

### 9.6 Ledger sentences (assessment, no side)

- Clipped score: "Điểm đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn."
- Limit excluded: "Không hiển thị hạn mức mô phỏng cho hồ sơ này."

### 9.7 Fallback

A code absent from `/codes`: "Hệ thống trả về một thông báo chưa được hỗ trợ. Vui lòng thử lại sau." The code is never shown (protocol test T-3).

### 9.8 Interface texts (version 4, with the settings menu of version 5)

Texts of the interface that carry no API value, each printed as written. Source: "mockup" = `direction-ab-01.html`, the design reference of row OD-P9-1; "proposed" = proposed in STEP 9.2 Pha 0 and approved with row OD-P9-6; "row OD-P9-7" = the settings menu of version 5; "version 6" = proposed in draft 01 of version 6, approved with its row.

| Place | Text | Source |
|---|---|---|
| settings menu, button | "Cài đặt" | row OD-P9-7 |
| settings menu, language legend | "Ngôn ngữ" | row OD-P9-7 |
| settings menu, language options | "Tiếng Việt" · "English" | row OD-P9-7 |
| settings menu, theme legend | "Giao diện" | row OD-P9-7 |
| settings menu, theme options | "Sáng" · "Tối" | row OD-P9-7 |
| page description (document metadata, not shown on the page), both languages | "Thẩm định tín dụng mô phỏng trên hồ sơ minh hoạ." · English pages: "Simulated credit assessment on illustrative profiles." | version 6 |
| S1, heading of the profile list | "Danh sách hồ sơ" | proposed |
| page title of S1 | "Tra cứu hồ sơ" | proposed (screen name, section 4) |
| page title of S2 | "Kết quả hồ sơ" | proposed (screen name, section 4) |
| page title of ST-16 | "Không tìm thấy trang" | proposed |
| page title of the two error pages (ST-17) | "Đã xảy ra sự cố" | proposed (heading of 9.3) |
| heading of ST-4 | "Không tìm thấy hồ sơ" | proposed |
| heading of ST-5 | "Không kết nối được tới dịch vụ chấm điểm" | mockup |
| heading of ST-6 | "Dịch vụ chấm điểm chưa sẵn sàng" | proposed |
| heading of ST-15 | "Đã xảy ra sự cố" | proposed (heading of 9.3) |
| ledger, unit after the score figure (outside the value element) | "điểm" | mockup |
| heading of the explanation panel (reasons and waterfall) | "Vì sao có kết quả này" | mockup |
| waterfall heading | "Từ điểm khởi đầu tới điểm mô phỏng" | mockup |
| "Cách đọc" disclosure, summary | "Cách đọc biểu đồ" | mockup |
| "Cách đọc" disclosure, body before the grade sentence of section 10 | "Thanh đầu tiên là điểm khởi đầu. Mỗi thanh tiếp theo bắt đầu ở chỗ thanh trước dừng lại và cộng hoặc trừ điểm của một yếu tố." | proposed |
| What-if field group, label of the base value | "Hồ sơ gốc" | mockup |
| range rail, marker of the base value (`aria-hidden`) | "gốc" | mockup |
| range rail, marker of the typed value (`aria-hidden`) | "mới" | mockup |
| What-if result heading (focus target after a run) | "Kết quả kịch bản" | proposed |
| before/after table, first column header | "Chỉ tiêu" | mockup |
| before/after and edited-field tables, base column header | "Gốc" | mockup |
| before/after and edited-field tables, scenario column header | "Kịch bản" | mockup |
| before/after and edited-field tables, change column header | "Thay đổi" | mockup |
| heading of the reason-change chips | "Lý do chính thay đổi" | mockup |
| edited-field table, first column header | "Điểm của trường đã sửa" | mockup |
| label of the value sent, shown back in the result | "Giá trị đã gửi" | proposed |
| warning notice, lead word before its sentence | "Cảnh báo." | mockup |

### 9.9 English interface texts (version 5)

Each English text of the interface that carries no API value, at the place of the Vietnamese text named. Source: "Owner 22:39" = approved by the Owner at 22:39 on 2026-11-30 (`owner-words-p93-english-texts-2239.txt`); "Owner 22:21" = the Owner's text of 22:21.

| Place (Vietnamese text) | English text | Source |
|---|---|---|
| product descriptor ("Thẩm định tín dụng mô phỏng") | Simulated credit assessment | Owner 22:39 |
| source line, fixtures ("Nguồn: dữ liệu minh hoạ cố định") | Source: fixed illustrative data | Owner 22:39 |
| source line, service ("Nguồn: dịch vụ chấm điểm cục bộ") | Source: local scoring service | Owner 22:39 |
| search box label ("Mã hồ sơ") | Profile ID | Owner 22:39 |
| settings menu, button ("Cài đặt") | Settings | Owner 22:39 |
| settings menu, language legend ("Ngôn ngữ") | Language | Owner 22:39 |
| settings menu, language options | "Tiếng Việt" · "English" (each in its own language) | Owner 22:39 |
| settings menu, theme legend ("Giao diện") | Theme | Owner 22:39 |
| settings menu, theme options ("Sáng" · "Tối") | Light · Dark | Owner 22:39 |
| S1 heading and page title ("Tra cứu hồ sơ") | Profile lookup | Owner 22:39 |
| S2 heading and page title ("Kết quả hồ sơ") | Profile result | Owner 22:39 |
| S1, heading of the profile list ("Danh sách hồ sơ") | Profile list | Owner 22:39 |
| page title of ST-16 ("Không tìm thấy trang") | Page not found | Owner 22:39 |
| page title and heading of the error pages, heading of ST-15 ("Đã xảy ra sự cố") | Something went wrong | Owner 22:39 |
| heading of ST-4 ("Không tìm thấy hồ sơ") | Profile not found | Owner 22:39 |
| heading of ST-5 ("Không kết nối được tới dịch vụ chấm điểm") | Cannot reach the scoring service | Owner 22:39 |
| heading of ST-6 ("Dịch vụ chấm điểm chưa sẵn sàng") | The scoring service is not ready | Owner 22:39 |
| link of ST-4 and ST-16 ("Về trang tra cứu") | Back to profile lookup | Owner 22:39 |
| retry button ("Thử lại") | Try again | Owner 22:39 |
| ST-1 ("Đang tải kết quả hồ sơ…") | Loading the profile result… | Owner 22:39 |
| ST-2 ("Chưa có hồ sơ nào được chọn. …") | No profile is selected. Choose an illustrative profile or enter a profile ID. | Owner 22:39 |
| ST-3 ("Hiện chưa có hồ sơ nào để tra cứu.") | There are no profiles to look up yet. | Owner 22:39 |
| ST-5 sentence | The scoring service cannot be reached. Please try again in a few minutes. | Owner 22:39 |
| ST-6 sentence | The scoring service is starting or not ready yet. Please try again in a few minutes. | Owner 22:39 |
| ST-7, ledger area | The system could not compute a simulated result for this profile. | Owner 22:39 |
| ST-7, What-if disabled | What-if scenarios are not available for this profile yet. | Owner 22:39 |
| ST-12, notice | The scenario could not run. Please see the message under each field. | Owner 22:39 |
| ST-12, no result ("Chưa có kết quả kịch bản") | No scenario result yet | Owner 22:39 |
| ST-14, What-if panel | The what-if rules could not be loaded. Please try again. | Owner 22:39 |
| ST-16 sentence ("Không tìm thấy trang này.") | This page cannot be found. | Owner 22:39 |
| ledger, unit after the score figure ("điểm") | points | Owner 22:39 |
| points unit after row and table values ("điểm") | pts | Owner 22:39 |
| amount unit ("ĐVT") | CU | Owner 22:39 |
| "Mô phỏng" badge | Simulated | Owner 22:39 |
| "Dữ liệu minh hoạ" badge | Illustrative data | Owner 22:39 |
| heading of the explanation panel ("Vì sao có kết quả này") | Why this result | Owner 22:39 |
| waterfall heading ("Từ điểm khởi đầu tới điểm mô phỏng") | From the base points to the simulated score | Owner 22:39 |
| waterfall start row ("Điểm khởi đầu") | Base points | Owner 22:21 |
| waterfall note ("Đây là giải thích của mô hình, không phải nguyên nhân.") | This is an explanation of the model, not a cause. | Owner 22:39 |
| waterfall hint ("Tổng các thanh có thể lệch nhẹ …") | The bars may not add up exactly to the simulated score because of rounding. | Owner 22:39 |
| waterfall clipped note ("Điểm hiển thị đã chạm giới hạn …") | The shown score reached the limit of the score scale, so it does not equal the sum of the bars. | Owner 22:39 |
| "Cách đọc" disclosure, summary ("Cách đọc biểu đồ") | How to read the chart | Owner 22:39 |
| "Cách đọc" disclosure, body ("Thanh đầu tiên là điểm khởi đầu. …") | The first bar shows the base points. Each next bar starts where the previous one stops and adds or subtracts the points of one factor. | Owner 22:39 |
| "Cách đọc" disclosure, grade sentence of section 10 | The risk grade is a relative rank by simulated score, not a validated level of risk. | Owner 22:39 |
| What-if field group, label of the base value ("Hồ sơ gốc") | Base profile | Owner 22:39 |
| base value missing ("Chưa có trong hồ sơ") | Not in the profile | Owner 22:39 |
| comparison caption ("chỉ để đối chiếu") | for comparison only | Owner 22:39 |
| range text, common range ("Khoảng thường gặp") | Common range | Owner 22:39 |
| range text, accepted range ("Khoảng hệ thống chấp nhận") | Accepted range | Owner 22:21 |
| range rail, base marker ("gốc") | base | Owner 22:39 |
| range rail, typed marker ("mới") | new | Owner 22:39 |
| run button ("Chạy kịch bản") | Run scenario | Owner 22:39 |
| What-if result heading ("Kết quả kịch bản") | Scenario result | Owner 22:39 |
| before/after table, first column ("Chỉ tiêu") | Item | Owner 22:39 |
| base column ("Gốc") | Base | Owner 22:39 |
| scenario column ("Kịch bản") | Scenario | Owner 22:39 |
| change column ("Thay đổi") | Change | Owner 22:39 |
| reason-change chips heading ("Lý do chính thay đổi") | Changes in main reasons | Owner 22:39 |
| chip "Mới xuất hiện" | New | Owner 22:39 |
| chip "Không còn" | Dropped | Owner 22:39 |
| chip "Giữ nguyên" | Kept | Owner 22:39 |
| edited-field table, first column ("Điểm của trường đã sửa") | Points of the edited fields | Owner 22:39 |
| value sent ("Giá trị đã gửi") | Value sent | Owner 22:39 |
| warning lead word ("Cảnh báo.") | Warning. | Owner 22:39 |
| footer statement (section 10) | The score, grade and limit above are simulated results for research, not an official credit score, not a policy and not an offer of credit. | Owner 22:39 |
| amount footnote (section 7.1) | CU: the currency unit of the source data, not converted. | Owner 22:39 |
| What-if statement (section 10) | A scenario result is a simulated response of the model, not a cause. The system recommends no action. | Owner 22:39 |

The English texts of section 5 (labels, directions, grade change) are the same as the rows above where they share a place, and are counted with them; their sources are those of this table, with "Simulated credit score", "Risk grade", "Simulated limit", "Main reasons", "Other factors (combined)", "Simulated score", "Try a what-if scenario", "Raises risk", "Lowers risk", "No effect", "Grade changed" and "Grade unchanged" Owner 22:39.

### 9.10 English code sentences (version 5)

| Code | English sentence | Without a label or side | Source |
|---|---|---|---|
| `value-below-hard-range` | {field} is below the lowest value the system accepts ({a}). Please check the number you entered. | The value is below the lowest value the system accepts. Please check the number you entered. | Owner 22:39 |
| `value-above-hard-range` | {field} is above the highest value the system accepts ({b}). You may have typed extra digits; please check. | The value is above the highest value the system accepts. Please check. | Owner 22:39 |
| `value-sign-not-allowed` | {field} must be greater than 0. | The value must be greater than 0. | Owner 22:39 |
| `value-missing-not-allowed` | Please enter {field}. This field cannot be empty. | Please enter a value. This field cannot be empty. | Owner 22:39 |
| `value-type-malformed` | {field} must be a number, made only of digits and separators. | The value must be a number, made only of digits and separators. | Owner 22:39 |
| `value-not-finite` | {field} is not a valid number. | The value is not a valid number. | Owner 22:39 |
| `residual-above-tau`, side `scenario` | The system cannot explain the scenario reliably enough, so no result is shown. Try a different value. | — | Owner 22:39 |
| `residual-above-tau`, side `base` | The system cannot explain the base profile reliably enough, so no result is shown. Choose another profile. | The system cannot explain this profile reliably enough, so no result is shown. | Owner 22:39 |
| `production-value-not-finite` | The system could not compute a result for {side}. Try again or choose another profile. | The system could not compute a result for this profile. Try again or choose another profile. | Owner 22:39 |
| any other code of class `evaluation` | The system could not compute a result for {side} of this profile. | The system could not compute a result for this profile. | Owner 22:39 |
| system fault (9.3) | The system ran into a problem while handling this request. Please try again later; if it still fails, tell the administrator. | — | Owner 22:39 |
| `application-not-found` (ST-4) | No profile was found with the ID {id}. Please check the ID. | No profile was found. Please check the ID. | Owner 22:39 |
| `value-outside-warning-range` | {field} is outside the common range ({a} – {b}). The result is still computed but is less reliable, because the model has seen few such values. | The value is outside the common range. The result is still computed but is less reliable. | Owner 22:39 |
| any code equal to a `cross_field_rules[].code` | {field} is greater than the profile's {base}. Please check; this is a warning, not a refusal. | Two values of the profile need checking; this is a warning, not a refusal. | Owner 22:39 |
| `score-clipped` | The score of {side} reached the limit of the score scale, so it is shown at that limit. | The score reached the limit of the score scale, so it is shown at that limit. | Owner 22:39 |
| `limit-excluded` | No simulated limit is shown for this profile, so there is no limit change. | — | Owner 22:39 |
| `no-change` | The scenario changes no value of the base profile; the result is the same as the base profile. | — | Owner 22:39 |
| `value-beyond-model-clip` | {field} is outside the region the model learned from; the result is less reliable. | The value is outside the region the model learned from; the result is less reliable. | Owner 22:39 |
| ledger, limit excluded (9.6) | No simulated limit is shown for this profile. | — | Owner 22:39 |
| fallback (9.7) | The system returned a message that is not supported yet. Please try again later. | — | Owner 22:39 |

## 10. Simulated wording (plan.md principle 7)

- Badge "Mô phỏng" ("Simulated" on English pages) beside every score and limit, in every state, **unconditional**. An envelope whose `simulated` is not true is a system fault (ST-15) and shows no result.
- Footer: "Điểm, bậc và hạn mức trên đây là kết quả mô phỏng phục vụ nghiên cứu, không phải điểm tín dụng chính thức, không phải chính sách hay đề nghị cấp tín dụng." (English in section 9.9.)
- On every What-if result: "Kết quả kịch bản là phản ứng mô phỏng của mô hình, không phải nguyên nhân. Hệ thống không khuyến nghị hành động nào." (the meaning of the envelope `statement`, which the interface does not print raw; the API serves it in every assessment and What-if response; English in section 9.9).
- Under the waterfall: the note of section 6.
- Badge "Dữ liệu minh hoạ" ("Illustrative data") on every profile whose `synthetic` is true and on every fixture screen.
- The grade is a relative order of the simulated score, not a validated level of risk (row OD-P8-7); the "Cách đọc" disclosure says so: "Bậc rủi ro là thứ hạng tương đối theo điểm mô phỏng, không phải mức rủi ro đã được kiểm định." (English in section 9.9.)

## 11. Accessibility (WCAG 2.2 AA, as these checks show)

- Contrast as section 2.2, computed by the unit test of protocol section 8; no colour-only meaning (every change has a sign and words; each grade has its code and name; each bar has its value in text).
- Keyboard: every action by Tab in reading order; focus ring 2 px `--accent`, 2 px offset, never hidden by the top bar; Enter runs the scenario; after a run, focus moves to the notice (refused) or to the result heading (evaluated); the settings menu as section 3.1; each ledger figure is one Tab stop at every width, named by its own cell label text, so a figure that scrolls (section 7.1) can be moved by keyboard; the three stops come after the top bar and before the first reason.
- Screen readers: the What-if result region `aria-live="polite"`; refusals `role="alert"`; inputs with an error `aria-invalid="true"`; hints and errors linked by `aria-describedby`; the rail, the scale and the waterfall bars `aria-hidden`, their values in text; one `h1` per page, headings in order; a page title per screen; table header cells for every column; `lang` of the page from the language choice, `vi` by default; the two language options carry their own `lang`.
- Text resize to 200 % without loss; targets: inputs and main buttons ≥ 44 px high, chips ≥ 32 px; inputs ≥ 16 px text.
- Claim: these checks pass; a full conformance audit is not made.

## 12. Responsive and layout measures

Measures from `direction-ab-01.html` (the design reference; the design review compares each screen with them and lists every deviation):

| Element | Measure |
|---|---|
| page | content width at most 1320 px, centred; gutter 28 px (16 px below 820 px) |
| top bar | at least 64 px high; search at most 420 px wide |
| ledger | three cells in the ratio 1.25 : 1 : 1.1, rules between them, cell padding 22 × 26 px |
| main grid (≥ 1100 px) | explanation and What-if in the ratio 1.35 : 1, gap 24 px |
| panels | padding 22 × 24 px |
| reason row | marker column 28 px, label, points column |
| waterfall row | label and track columns in the ratio 1.1 : 2.4, and a value column wide enough for the longest value of the chart with its unit (section 6); row height at least 34 px |

- Desktop ≥ 1100 px: ledger of three cells; explanation and What-if side by side.
- Tablet 820–1099 px: ledger of three cells; explanation, then What-if.
- Phone < 820 px: ledger cells stacked, a figure wider than its cell scrolling inside the cell (section 7.1); waterfall rows with label and value on one line, bar under them; range-rail middle label on its own line; base value and input stacked below 480 px; below 480 px the reason row puts the signed points under the label, right-aligned in the label column.
- Result tables, at every width: the before/after table and the edited-field points table each use the hint size of the type scale with cells padded `--space-2` × `--space-hair` and draw each row in two lines (the row's label across the first line, in the edited-field points table with the value sent beside it, then the base, scenario and change figures in three equal columns, the header row drawn the same way) whenever the What-if result area is narrower than that table's four-column width: 568 px for the before/after table (computed for the widest score, grade and limit texts of the stress fixtures, in both languages) and 663 px for the edited-field points table (computed for the widest value inside each editable field's hard range, with any number of fraction digits, both fields in one table, and the points of the stress fixtures, in both languages); otherwise each of its rows stays on one line.
- 390 px check: Playwright device emulation at 390 × 844, light and dark, every state, in both languages; each test asserts the layout viewport width equals 390 and the page is not wider than the viewport. One tablet-width screenshot per screen and language, or "not checked" recorded.
- Real phone (Owner, once at STEP 9.3): fixture mode only, a production build, reachable from the phone only for that check, never while the locked-entry service runs (protocol section 9); one short English pass after the STEP 9.3 Pha 4 fix round.

## 13. Quality bar (checks)

1. Static check: no colour literal, font size, radius or spacing value outside the tokens file and the scales of section 2.
2. No unstyled browser control and no framework default page reachable (ST-16, ST-17).
3. No text cut by an ellipsis: a stress fixture with the longest `label_vi_short` and `label_vi` of the committed `docs/business-labels-vi.md` (document text, not an output of the locked entry), the largest invented figures and a long identifier wraps at desktop and at 390 px, in both languages.
4. Figures in tables use the tabular mono font and align right.
5. No layout shift between ST-1 and the loaded state (same boxes, checked by Playwright).
6. The three font families load from the local files with Vietnamese glyphs (font check in Playwright).
7. Each item of the negative reference (default framework theme; internal URLs; raw technical labels; truncated cells; no branding; inconsistent number formats) is a line of the design-review checklist.
8. The design review compares each screen with the measures of section 12 and lists every deviation.

## 14. Never shown, never stored

- Never shown: internal URLs, hosts, ports, HTTP status codes, stack traces, exception names, framework names, raw codes, column names, `label_mark` text, the raw `direction` strings, model or file names, hashes (the `/health` commit included), run identifiers, the unclipped `score`, `score_change`, the probability of default, the label and fairness-only columns, any statistic of the data, the raw envelope `statement`, and the texts "undefined", "null", "NaN", "Infinity", "[object Object]".
- Browser storage holds only profile identifiers of recent look-ups, the theme choice and the language choice (the cookie of section 3.2), never a result.

## 15. Empty and unexpected values

| Value | Screen |
|---|---|
| an empty number (`other_points`, `editable_points[].points`, `limit_change`, a part of `edited_field_points`) | "—", with its sentence where one exists |
| `limit` when `limit_excluded` | "—" with the limit sentence |
| `direction` outside the three values | no marker, no direction words |
| `rank` not a whole step of `count` | chip and name without the scale |
| a body that is not the envelope, or `api_version` other than `v1` | ST-15 |
| a rules field with `levels` not null | read-only field |
| "≈" and the clipped sentence | per side of the before/after table |
| a grade code outside the English table (English pages) | the code alone, no name |
