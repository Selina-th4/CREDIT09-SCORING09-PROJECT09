// The formatting module: every exported function takes one value and returns its screen text.
// Score, score change and points arrive as integer counts of units of 10^-decimals; the decimal point is placed
// in their digits as text. Every other number is printed with all the digits it was served with. Separators are
// vi-VN ("." for thousands, "," for decimals) and the minus sign is the true minus "−".

export interface UnitCount {
  readonly units: number;
  readonly decimals: number;
}

export interface ScoreValue extends UnitCount {
  readonly approximate: boolean;
}

export interface OptionalUnitCount {
  readonly units: number | null;
  readonly decimals: number;
}

const DASH = "—";
const MINUS = "−";
const INTEGER_TEXT = /^-?\d+$/;
const PLAIN_DECIMAL_TEXT = /^(-?)(\d+)(?:\.(\d+))?$/;

function groupThousands(digits: string): string {
  return digits.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}

function isZeroText(digits: string): boolean {
  return /^0*$/.test(digits.replace(",", "").replace(/\./g, ""));
}

// Returns the unsigned text of a unit count and its sign, or null when the count or decimals are not whole numbers.
function placePoint(value: UnitCount): { negative: boolean; text: string } | null {
  if (!Number.isInteger(value.units) || !Number.isInteger(value.decimals) || value.decimals < 0) {
    return null;
  }
  const raw = String(value.units);
  if (!INTEGER_TEXT.test(raw)) {
    return null;
  }
  const negative = raw.startsWith("-");
  const digits = negative ? raw.slice(1) : raw;
  if (value.decimals === 0) {
    return { negative, text: groupThousands(digits) };
  }
  const padded = digits.padStart(value.decimals, "0");
  const split = new RegExp(`^(\\d*)(\\d{${value.decimals}})$`).exec(padded);
  if (split === null) {
    return null;
  }
  const whole = split[1] === "" || split[1] === undefined ? "0" : split[1];
  return { negative, text: `${groupThousands(whole)},${split[2] ?? ""}` };
}

function signed(part: { negative: boolean; text: string }, withPlus: boolean): string {
  if (isZeroText(part.text)) {
    return "0";
  }
  if (part.negative) {
    return `${MINUS}${part.text}`;
  }
  return withPlus ? `+${part.text}` : part.text;
}

// The digits a served number holds, as vi-VN text; exponent forms use explicit fraction-digit options.
function servedText(value: number): { negative: boolean; text: string } | null {
  if (!Number.isFinite(value)) {
    return null;
  }
  const raw = String(value);
  const plain = PLAIN_DECIMAL_TEXT.exec(raw);
  if (plain !== null) {
    const whole = groupThousands(plain[2] ?? "0");
    return { negative: plain[1] === "-", text: plain[3] === undefined ? whole : `${whole},${plain[3]}` };
  }
  const text = new Intl.NumberFormat("vi-VN", {
    useGrouping: true,
    minimumFractionDigits: 0,
    maximumFractionDigits: 20,
  }).format(value);
  return { negative: text.startsWith("-"), text: text.replace(/^-/, "") };
}

export function formatScore(value: ScoreValue): string {
  const part = placePoint(value);
  if (part === null) {
    return DASH;
  }
  const text = signed(part, false);
  return value.approximate ? `≈ ${text}` : text;
}

export function formatScoreChange(value: UnitCount): string {
  const part = placePoint(value);
  return part === null ? DASH : signed(part, true);
}

export function formatPoints(value: UnitCount): string {
  const part = placePoint(value);
  return part === null ? DASH : `${signed(part, false)} điểm`;
}

export function formatSignedPoints(value: UnitCount): string {
  const part = placePoint(value);
  return part === null ? DASH : `${signed(part, true)} điểm`;
}

export function formatOptionalPoints(value: OptionalUnitCount): string {
  return value.units === null ? DASH : formatPoints({ units: value.units, decimals: value.decimals });
}

export function formatOptionalSignedPoints(value: OptionalUnitCount): string {
  return value.units === null ? DASH : formatSignedPoints({ units: value.units, decimals: value.decimals });
}

export function formatNumber(value: number | null): string {
  if (value === null) {
    return DASH;
  }
  const part = servedText(value);
  return part === null ? DASH : signed(part, false);
}

export function formatNumberChange(value: number | null): string {
  if (value === null) {
    return DASH;
  }
  const part = servedText(value);
  return part === null ? DASH : signed(part, true);
}

export function formatAmount(value: number | null): string {
  const text = formatNumber(value);
  return text === DASH ? DASH : `${text} ĐVT`;
}
