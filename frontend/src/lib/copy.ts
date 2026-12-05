import type { CodeRecord, GradeInfo, Labels, Side } from "./api-types";
import type { Language } from "./language";

// The screen sentences, keyed by code, in Vietnamese (the default) and English. A code with no sentence of its own
// takes the sentence of its class, the class read from /codes; a code absent from /codes takes the fallback, unless it
// is a served cross-field rule code. A raw code is never part of a sentence.

// A range inside a sentence keeps its two ends on one line: no-break spaces stand on both sides of its dash, and a
// word joiner follows the dash, since a line may otherwise break right after a dash.
const NO_BREAK_SPACE = String.fromCharCode(160);
const WORD_JOINER = String.fromCharCode(0x2060);
const RANGE_DASH = `${NO_BREAK_SPACE}–${WORD_JOINER}${NO_BREAK_SPACE}`;

export interface SentenceValues {
  // The label of the record's field in the page language (label_vi_short or label_en), when it can be found.
  readonly field?: string;
  // The label of the base field of the cross-field rule whose code equals the warning code, in the page language.
  readonly base?: string;
  // Range ends from range_codes, already formatted by the formatting module.
  readonly a?: string;
  readonly b?: string;
  // The identifier the officer typed (not-found state), escaped by the renderer.
  readonly identifier?: string;
}

type Template = (values: SentenceValues, side: Side | null) => string;

export const FALLBACK_SENTENCE = "Hệ thống trả về một thông báo chưa được hỗ trợ. Vui lòng thử lại sau.";
export const SYSTEM_FAULT_SENTENCE =
  "Hệ thống đang gặp sự cố khi xử lý yêu cầu này. Vui lòng thử lại sau; nếu vẫn lỗi, báo cho người quản trị.";
export const ERROR_PAGE_HEADING = "Đã xảy ra sự cố";
export const UNREACHABLE_SENTENCE = "Không kết nối được tới dịch vụ chấm điểm. Vui lòng thử lại sau ít phút.";
export const NOT_READY_SENTENCE =
  "Dịch vụ chấm điểm đang khởi động hoặc chưa sẵn sàng. Vui lòng thử lại sau ít phút.";
export const EMPTY_SENTENCE = "Chưa có hồ sơ nào được chọn. Chọn một hồ sơ minh hoạ hoặc nhập mã hồ sơ.";
export const EMPTY_LIST_SENTENCE = "Hiện chưa có hồ sơ nào để tra cứu.";
export const ASSESSMENT_REFUSED_SENTENCE = "Hệ thống không tính được kết quả mô phỏng cho hồ sơ này.";
export const WHATIF_DISABLED_SENTENCE = "Chưa thể thử kịch bản cho hồ sơ này.";
export const REFUSED_INPUT_NOTICE = "Chưa chạy được kịch bản. Vui lòng xem các lỗi dưới từng ô.";
export const NO_SCENARIO_RESULT = "Chưa có kết quả kịch bản";
export const RULES_FAILED_SENTENCE = "Chưa tải được quy tắc thử kịch bản. Vui lòng thử lại.";
export const PAGE_NOT_FOUND_SENTENCE = "Không tìm thấy trang này.";
export const LEDGER_CLIPPED_SENTENCE = "Điểm đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn.";
export const LEDGER_LIMIT_EXCLUDED_SENTENCE = "Không hiển thị hạn mức mô phỏng cho hồ sơ này.";
export const RETRY_LABEL = "Thử lại";

function sideWord(side: Side): string {
  return side === "base" ? "hồ sơ gốc" : "kịch bản";
}

function notFound(values: SentenceValues): string {
  return values.identifier === undefined
    ? "Không tìm thấy hồ sơ. Vui lòng kiểm tra lại mã."
    : `Không tìm thấy hồ sơ có mã ${values.identifier}. Vui lòng kiểm tra lại mã.`;
}

export const OWN_SENTENCES: Readonly<Record<string, Template>> = {
  "value-below-hard-range": (v) => (v.field !== undefined && v.a !== undefined
    ? `${v.field} thấp hơn mức nhỏ nhất hệ thống chấp nhận (${v.a}). Vui lòng kiểm tra lại số đã nhập.`
    : "Giá trị thấp hơn mức nhỏ nhất hệ thống chấp nhận. Vui lòng kiểm tra lại số đã nhập."),
  "value-above-hard-range": (v) => (v.field !== undefined && v.b !== undefined
    ? `${v.field} cao hơn mức lớn nhất hệ thống chấp nhận (${v.b}). Có thể đã nhập thừa chữ số; vui lòng kiểm tra lại.`
    : "Giá trị cao hơn mức lớn nhất hệ thống chấp nhận. Vui lòng kiểm tra lại."),
  "value-sign-not-allowed": (v) => (v.field !== undefined ? `${v.field} phải lớn hơn 0.` : "Giá trị phải lớn hơn 0."),
  "value-missing-not-allowed": (v) => (v.field !== undefined
    ? `Vui lòng nhập ${v.field}. Ô này không được để trống.`
    : "Vui lòng nhập giá trị. Ô này không được để trống."),
  "value-type-malformed": (v) => (v.field !== undefined
    ? `${v.field} phải là một số, chỉ gồm chữ số và dấu phân cách.`
    : "Giá trị phải là một số, chỉ gồm chữ số và dấu phân cách."),
  "value-not-finite": (v) => (v.field !== undefined
    ? `${v.field} không phải là một số hợp lệ.`
    : "Giá trị không phải là một số hợp lệ."),
  "residual-above-tau": (_v, side) => {
    if (side === "scenario") {
      return "Hệ thống không giải thích được đủ tin cậy cho kịch bản nên không hiển thị kết quả. Hãy thử một giá trị khác.";
    }
    return side === "base"
      ? "Hệ thống không giải thích được đủ tin cậy cho hồ sơ gốc nên không hiển thị kết quả. Hãy chọn hồ sơ khác."
      : "Hệ thống không giải thích được đủ tin cậy cho hồ sơ này nên không hiển thị kết quả.";
  },
  "production-value-not-finite": (_v, side) => (side === null
    ? "Hệ thống không tính được kết quả cho hồ sơ này. Hãy thử lại hoặc chọn hồ sơ khác."
    : `Hệ thống không tính được kết quả cho ${sideWord(side)}. Hãy thử lại hoặc chọn hồ sơ khác.`),
  "value-outside-warning-range": (v) => (v.field !== undefined && v.a !== undefined && v.b !== undefined
    ? `${v.field} nằm ngoài khoảng thường gặp (${v.a}${RANGE_DASH}${v.b}). Kết quả vẫn được tính nhưng kém tin cậy hơn, vì mô hình ít gặp giá trị như vậy.`
    : "Giá trị nằm ngoài khoảng thường gặp. Kết quả vẫn được tính nhưng kém tin cậy hơn."),
  "score-clipped": (_v, side) => (side === null
    ? "Điểm đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn."
    : `Điểm của ${sideWord(side)} đã chạm giới hạn của thang điểm nên được hiển thị ở mức giới hạn.`),
  "limit-excluded": () => "Không hiển thị hạn mức mô phỏng cho hồ sơ này, nên không có mức thay đổi hạn mức.",
  "no-change": () => "Kịch bản không thay đổi giá trị nào so với hồ sơ gốc; kết quả giống hồ sơ gốc.",
  "value-beyond-model-clip": (v) => (v.field !== undefined
    ? `${v.field} nằm ngoài vùng mô hình đã học; kết quả kém tin cậy hơn.`
    : "Giá trị nằm ngoài vùng mô hình đã học; kết quả kém tin cậy hơn."),
  "application-not-found": (v) => notFound(v),
  "service-not-ready": () => NOT_READY_SENTENCE,
};

function crossField(values: SentenceValues): string {
  return values.field !== undefined && values.base !== undefined
    ? `${values.field} đang lớn hơn ${values.base} của hồ sơ. Vui lòng kiểm tra lại; đây là cảnh báo, không phải từ chối.`
    : "Có hai giá trị của hồ sơ cần kiểm tra lại; đây là cảnh báo, không phải từ chối.";
}

// English sentences, the same codes and the same branches as the Vietnamese ones.
function sideWordEn(side: Side): string {
  return side === "base" ? "the base profile" : "the scenario";
}

function notFoundEn(values: SentenceValues): string {
  return values.identifier === undefined
    ? "No profile was found. Please check the ID."
    : `No profile was found with the ID ${values.identifier}. Please check the ID.`;
}

export const OWN_SENTENCES_EN: Readonly<Record<string, Template>> = {
  "value-below-hard-range": (v) => (v.field !== undefined && v.a !== undefined
    ? `${v.field} is below the lowest value the system accepts (${v.a}). Please check the number you entered.`
    : "The value is below the lowest value the system accepts. Please check the number you entered."),
  "value-above-hard-range": (v) => (v.field !== undefined && v.b !== undefined
    ? `${v.field} is above the highest value the system accepts (${v.b}). You may have typed extra digits; please check.`
    : "The value is above the highest value the system accepts. Please check."),
  "value-sign-not-allowed": (v) => (v.field !== undefined ? `${v.field} must be greater than 0.` : "The value must be greater than 0."),
  "value-missing-not-allowed": (v) => (v.field !== undefined
    ? `Please enter ${v.field}. This field cannot be empty.`
    : "Please enter a value. This field cannot be empty."),
  "value-type-malformed": (v) => (v.field !== undefined
    ? `${v.field} must be a number, made only of digits and separators.`
    : "The value must be a number, made only of digits and separators."),
  "value-not-finite": (v) => (v.field !== undefined
    ? `${v.field} is not a valid number.`
    : "The value is not a valid number."),
  "residual-above-tau": (_v, side) => {
    if (side === "scenario") {
      return "The system cannot explain the scenario reliably enough, so no result is shown. Try a different value.";
    }
    return side === "base"
      ? "The system cannot explain the base profile reliably enough, so no result is shown. Choose another profile."
      : "The system cannot explain this profile reliably enough, so no result is shown.";
  },
  "production-value-not-finite": (_v, side) => (side === null
    ? "The system could not compute a result for this profile. Try again or choose another profile."
    : `The system could not compute a result for ${sideWordEn(side)}. Try again or choose another profile.`),
  "value-outside-warning-range": (v) => (v.field !== undefined && v.a !== undefined && v.b !== undefined
    ? `${v.field} is outside the common range (${v.a}${RANGE_DASH}${v.b}). The result is still computed but is less reliable, because the model has seen few such values.`
    : "The value is outside the common range. The result is still computed but is less reliable."),
  "score-clipped": (_v, side) => (side === null
    ? "The score reached the limit of the score scale, so it is shown at that limit."
    : `The score of ${sideWordEn(side)} reached the limit of the score scale, so it is shown at that limit.`),
  "limit-excluded": () => "No simulated limit is shown for this profile, so there is no limit change.",
  "no-change": () => "The scenario changes no value of the base profile; the result is the same as the base profile.",
  "value-beyond-model-clip": (v) => (v.field !== undefined
    ? `${v.field} is outside the region the model learned from; the result is less reliable.`
    : "The value is outside the region the model learned from; the result is less reliable."),
  "application-not-found": (v) => notFoundEn(v),
  "service-not-ready": () => "The scoring service is starting or not ready yet. Please try again in a few minutes.",
};

function crossFieldEn(values: SentenceValues): string {
  return values.field !== undefined && values.base !== undefined
    ? `${values.field} is greater than the profile's ${values.base}. Please check; this is a warning, not a refusal.`
    : "Two values of the profile need checking; this is a warning, not a refusal.";
}

const SYSTEM_FAULT_CLASSES: readonly string[] = ["input", "base row", "base row, Development", "API layer"];

interface SentenceSet {
  readonly own: Readonly<Record<string, Template>>;
  readonly crossField: (values: SentenceValues) => string;
  readonly side: (side: Side) => string;
  readonly evaluationSide: (side: string) => string;
  readonly evaluationNoSide: string;
  readonly notReady: string;
  readonly systemFault: string;
  readonly fallback: string;
}

const SENTENCES: Readonly<Record<Language, SentenceSet>> = {
  vi: {
    own: OWN_SENTENCES,
    crossField,
    side: sideWord,
    evaluationSide: (side) => `Hệ thống không tính được kết quả cho ${side} của hồ sơ này.`,
    evaluationNoSide: "Hệ thống không tính được kết quả cho hồ sơ này.",
    notReady: NOT_READY_SENTENCE,
    systemFault: SYSTEM_FAULT_SENTENCE,
    fallback: FALLBACK_SENTENCE,
  },
  en: {
    own: OWN_SENTENCES_EN,
    crossField: crossFieldEn,
    side: sideWordEn,
    evaluationSide: (side) => `The system could not compute a result for ${side} of this profile.`,
    evaluationNoSide: "The system could not compute a result for this profile.",
    notReady: "The scoring service is starting or not ready yet. Please try again in a few minutes.",
    systemFault: "The system ran into a problem while handling this request. Please try again later; if it still fails, tell the administrator.",
    fallback: "The system returned a message that is not supported yet. Please try again later.",
  },
};

// codeClass is the class of the record's code in /codes, or undefined when /codes does not hold the code.
export function sentenceFor(
  record: CodeRecord,
  codeClass: string | undefined,
  values: SentenceValues,
  crossFieldCodes: readonly string[],
  language: Language = "vi",
): string {
  const set = SENTENCES[language];
  if (codeClass === undefined) {
    return crossFieldCodes.includes(record.code) ? set.crossField(values) : set.fallback;
  }
  // A served code is looked up as an own key only, so a code equal to an inherited key gets no function of it.
  const own = Object.hasOwn(set.own, record.code) ? set.own[record.code] : undefined;
  if (own !== undefined) {
    return own(values, record.side);
  }
  if (codeClass === "warning" && crossFieldCodes.includes(record.code)) {
    return set.crossField(values);
  }
  if (codeClass === "evaluation") {
    return record.side === null ? set.evaluationNoSide : set.evaluationSide(set.side(record.side));
  }
  if (codeClass === "start") {
    return set.notReady;
  }
  return SYSTEM_FAULT_CLASSES.includes(codeClass) ? set.systemFault : set.fallback;
}

// The own sentence of a code in the page language (for the states that name a code directly).
export function ownSentence(code: string, values: SentenceValues, side: Side | null, language: Language): string | undefined {
  const own = SENTENCES[language].own;
  return Object.hasOwn(own, code) ? own[code]?.(values, side) : undefined;
}

// Interface texts, printed as written.
export const PRODUCT_BRAND = "CREDIT09";
export const PRODUCT_DESCRIPTOR = "Thẩm định tín dụng mô phỏng";
export const PAGE_DESCRIPTION = "Thẩm định tín dụng mô phỏng trên hồ sơ minh hoạ.";
export const SOURCE_FIXTURES = "Nguồn: dữ liệu minh hoạ cố định";
export const SOURCE_SERVICE = "Nguồn: dịch vụ chấm điểm cục bộ";
export const SEARCH_LABEL = "Mã hồ sơ";
export const LOOKUP_HEADING = "Tra cứu hồ sơ";
export const PROFILE_HEADING = "Kết quả hồ sơ";
export const PROFILE_LIST_HEADING = "Danh sách hồ sơ";
export const PAGE_TITLE_LOOKUP = "Tra cứu hồ sơ";
export const PAGE_TITLE_PROFILE = "Kết quả hồ sơ";
export const PAGE_TITLE_NOT_FOUND = "Không tìm thấy trang";
export const PAGE_TITLE_ERROR = "Đã xảy ra sự cố";
export const PROFILE_NOT_FOUND_HEADING = "Không tìm thấy hồ sơ";
export const UNREACHABLE_HEADING = "Không kết nối được tới dịch vụ chấm điểm";
export const NOT_READY_HEADING = "Dịch vụ chấm điểm chưa sẵn sàng";
export const SYSTEM_FAULT_HEADING = "Đã xảy ra sự cố";
export const BACK_TO_LOOKUP = "Về trang tra cứu";
export const LOADING_SENTENCE = "Đang tải kết quả hồ sơ…";
export const SIMULATED_BADGE = "Mô phỏng";
export const DEMO_DATA_BADGE = "Dữ liệu minh hoạ";
export const FOOTER_STATEMENT =
  "Điểm, bậc và hạn mức trên đây là kết quả mô phỏng phục vụ nghiên cứu, không phải điểm tín dụng chính thức, không phải chính sách hay đề nghị cấp tín dụng.";
export const AMOUNT_UNIT_NOTE = "ĐVT: đơn vị tiền của bộ dữ liệu gốc, không quy đổi.";
export const WARNING_LEAD = "Cảnh báo.";

// S2 texts: the ledger, the reasons and the waterfall.
export const SCORE_LABEL = "Điểm tín dụng mô phỏng";
export const SCORE_UNIT = "điểm";
export const GRADE_LABEL = "Bậc rủi ro";
export const LIMIT_LABEL = "Hạn mức mô phỏng";
export const EXPLANATION_HEADING = "Vì sao có kết quả này";
export const REASONS_HEADING = "Lý do chính";
export const DIRECTION_RAISES_RISK = "Làm tăng rủi ro";
export const DIRECTION_LOWERS_RISK = "Làm giảm rủi ro";
export const DIRECTION_NO_EFFECT = "Không ảnh hưởng";
export const WATERFALL_HEADING = "Từ điểm khởi đầu tới điểm mô phỏng";
export const WATERFALL_START_ROW = "Điểm khởi đầu";
export const WATERFALL_OTHERS_ROW = "Các yếu tố còn lại (gộp)";
export const WATERFALL_TOTAL_ROW = "Điểm mô phỏng";
export const WATERFALL_NOTE = "Đây là giải thích của mô hình, không phải nguyên nhân.";
export const WATERFALL_HINT = "Tổng các thanh có thể lệch nhẹ so với điểm mô phỏng do làm tròn.";
export const WATERFALL_CLIPPED_NOTE = "Điểm hiển thị đã chạm giới hạn thang điểm nên không bằng tổng các thanh.";
export const READING_SUMMARY = "Cách đọc biểu đồ";
export const READING_BODY =
  "Thanh đầu tiên là điểm khởi đầu. Mỗi thanh tiếp theo bắt đầu ở chỗ thanh trước dừng lại và cộng hoặc trừ điểm của một yếu tố.";
export const GRADE_READING =
  "Bậc rủi ro là thứ hạng tương đối theo điểm mô phỏng, không phải mức rủi ro đã được kiểm định.";
export const WHATIF_HEADING = "Thử kịch bản giả định";

// S3 texts: the What-if panel and its result.
export const BASE_VALUE_LABEL = "Hồ sơ gốc";
export const BASE_VALUE_MISSING = "Chưa có trong hồ sơ";
export const COMPARISON_CAPTION = "chỉ để đối chiếu";
export const WARNING_RANGE_LABEL = "Khoảng thường gặp";
export const HARD_RANGE_LABEL = "Khoảng hệ thống chấp nhận";
export const RAIL_BASE_MARK = "gốc";
export const RAIL_TYPED_MARK = "mới";
export const RUN_LABEL = "Chạy kịch bản";
export const RESULT_HEADING = "Kết quả kịch bản";
export const TABLE_HEAD_ITEM = "Chỉ tiêu";
export const TABLE_HEAD_BASE = "Gốc";
export const TABLE_HEAD_SCENARIO = "Kịch bản";
export const TABLE_HEAD_CHANGE = "Thay đổi";
export const GRADE_CHANGED = "Đổi bậc";
export const GRADE_UNCHANGED = "Không đổi bậc";
export const CHIPS_HEADING = "Lý do chính thay đổi";
export const CHIP_ADDED = "Mới xuất hiện";
export const CHIP_REMOVED = "Không còn";
export const CHIP_KEPT = "Giữ nguyên";
export const EDITED_POINTS_HEADING = "Điểm của trường đã sửa";
export const SENT_VALUE_LABEL = "Giá trị đã gửi";
export const AMOUNT_UNIT = "ĐVT";
export const WHATIF_STATEMENT =
  "Kết quả kịch bản là phản ứng mô phỏng của mô hình, không phải nguyên nhân. Hệ thống không khuyến nghị hành động nào.";

// The language options of the settings menu, each written in its own language in both page languages.
export const LANGUAGE_NAMES: Readonly<Record<Language, string>> = { vi: "Tiếng Việt", en: "English" };

// Every interface text in one set per language; the type makes a key missing from either set a compile error.
export interface Copy {
  readonly productDescriptor: string;
  readonly pageDescription: string;
  readonly sourceFixtures: string;
  readonly sourceService: string;
  readonly searchLabel: string;
  readonly settingsButton: string;
  readonly languageLegend: string;
  readonly themeLegend: string;
  readonly themeLight: string;
  readonly themeDark: string;
  readonly lookupHeading: string;
  readonly profileHeading: string;
  readonly profileListHeading: string;
  readonly pageTitleNotFound: string;
  readonly errorHeading: string;
  readonly profileNotFoundHeading: string;
  readonly unreachableHeading: string;
  readonly notReadyHeading: string;
  readonly backToLookup: string;
  readonly retryLabel: string;
  readonly loadingSentence: string;
  readonly emptySentence: string;
  readonly emptyListSentence: string;
  readonly unreachableSentence: string;
  readonly notReadySentence: string;
  readonly pageNotFoundSentence: string;
  readonly systemFaultSentence: string;
  readonly assessmentRefusedSentence: string;
  readonly whatifDisabledSentence: string;
  readonly rulesFailedSentence: string;
  readonly refusedInputNotice: string;
  readonly noScenarioResult: string;
  readonly ledgerClippedSentence: string;
  readonly ledgerLimitExcludedSentence: string;
  readonly simulatedBadge: string;
  readonly demoDataBadge: string;
  readonly footerStatement: string;
  readonly amountUnitNote: string;
  readonly warningLead: string;
  readonly scoreLabel: string;
  readonly scoreUnit: string;
  readonly pointsUnit: string;
  readonly amountUnit: string;
  readonly gradeLabel: string;
  readonly limitLabel: string;
  readonly explanationHeading: string;
  readonly reasonsHeading: string;
  readonly directionRaisesRisk: string;
  readonly directionLowersRisk: string;
  readonly directionNoEffect: string;
  readonly waterfallHeading: string;
  readonly waterfallStartRow: string;
  readonly waterfallOthersRow: string;
  readonly waterfallTotalRow: string;
  readonly waterfallNote: string;
  readonly waterfallHint: string;
  readonly waterfallClippedNote: string;
  readonly readingSummary: string;
  readonly readingBody: string;
  readonly gradeReading: string;
  readonly whatifHeading: string;
  readonly baseValueLabel: string;
  readonly baseValueMissing: string;
  readonly comparisonCaption: string;
  readonly warningRangeLabel: string;
  readonly hardRangeLabel: string;
  readonly railBaseMark: string;
  readonly railTypedMark: string;
  readonly runLabel: string;
  readonly resultHeading: string;
  readonly tableHeadItem: string;
  readonly tableHeadBase: string;
  readonly tableHeadScenario: string;
  readonly tableHeadChange: string;
  readonly gradeChanged: string;
  readonly gradeUnchanged: string;
  readonly chipsHeading: string;
  readonly chipAdded: string;
  readonly chipRemoved: string;
  readonly chipKept: string;
  readonly editedPointsHeading: string;
  readonly sentValueLabel: string;
  readonly whatifStatement: string;
}

export const COPY_VI: Copy = {
  productDescriptor: PRODUCT_DESCRIPTOR,
  pageDescription: PAGE_DESCRIPTION,
  sourceFixtures: SOURCE_FIXTURES,
  sourceService: SOURCE_SERVICE,
  searchLabel: SEARCH_LABEL,
  settingsButton: "Cài đặt",
  languageLegend: "Ngôn ngữ",
  themeLegend: "Giao diện",
  themeLight: "Sáng",
  themeDark: "Tối",
  lookupHeading: LOOKUP_HEADING,
  profileHeading: PROFILE_HEADING,
  profileListHeading: PROFILE_LIST_HEADING,
  pageTitleNotFound: PAGE_TITLE_NOT_FOUND,
  errorHeading: ERROR_PAGE_HEADING,
  profileNotFoundHeading: PROFILE_NOT_FOUND_HEADING,
  unreachableHeading: UNREACHABLE_HEADING,
  notReadyHeading: NOT_READY_HEADING,
  backToLookup: BACK_TO_LOOKUP,
  retryLabel: RETRY_LABEL,
  loadingSentence: LOADING_SENTENCE,
  emptySentence: EMPTY_SENTENCE,
  emptyListSentence: EMPTY_LIST_SENTENCE,
  unreachableSentence: UNREACHABLE_SENTENCE,
  notReadySentence: NOT_READY_SENTENCE,
  pageNotFoundSentence: PAGE_NOT_FOUND_SENTENCE,
  systemFaultSentence: SYSTEM_FAULT_SENTENCE,
  assessmentRefusedSentence: ASSESSMENT_REFUSED_SENTENCE,
  whatifDisabledSentence: WHATIF_DISABLED_SENTENCE,
  rulesFailedSentence: RULES_FAILED_SENTENCE,
  refusedInputNotice: REFUSED_INPUT_NOTICE,
  noScenarioResult: NO_SCENARIO_RESULT,
  ledgerClippedSentence: LEDGER_CLIPPED_SENTENCE,
  ledgerLimitExcludedSentence: LEDGER_LIMIT_EXCLUDED_SENTENCE,
  simulatedBadge: SIMULATED_BADGE,
  demoDataBadge: DEMO_DATA_BADGE,
  footerStatement: FOOTER_STATEMENT,
  amountUnitNote: AMOUNT_UNIT_NOTE,
  warningLead: WARNING_LEAD,
  scoreLabel: SCORE_LABEL,
  scoreUnit: SCORE_UNIT,
  pointsUnit: SCORE_UNIT,
  amountUnit: AMOUNT_UNIT,
  gradeLabel: GRADE_LABEL,
  limitLabel: LIMIT_LABEL,
  explanationHeading: EXPLANATION_HEADING,
  reasonsHeading: REASONS_HEADING,
  directionRaisesRisk: DIRECTION_RAISES_RISK,
  directionLowersRisk: DIRECTION_LOWERS_RISK,
  directionNoEffect: DIRECTION_NO_EFFECT,
  waterfallHeading: WATERFALL_HEADING,
  waterfallStartRow: WATERFALL_START_ROW,
  waterfallOthersRow: WATERFALL_OTHERS_ROW,
  waterfallTotalRow: WATERFALL_TOTAL_ROW,
  waterfallNote: WATERFALL_NOTE,
  waterfallHint: WATERFALL_HINT,
  waterfallClippedNote: WATERFALL_CLIPPED_NOTE,
  readingSummary: READING_SUMMARY,
  readingBody: READING_BODY,
  gradeReading: GRADE_READING,
  whatifHeading: WHATIF_HEADING,
  baseValueLabel: BASE_VALUE_LABEL,
  baseValueMissing: BASE_VALUE_MISSING,
  comparisonCaption: COMPARISON_CAPTION,
  warningRangeLabel: WARNING_RANGE_LABEL,
  hardRangeLabel: HARD_RANGE_LABEL,
  railBaseMark: RAIL_BASE_MARK,
  railTypedMark: RAIL_TYPED_MARK,
  runLabel: RUN_LABEL,
  resultHeading: RESULT_HEADING,
  tableHeadItem: TABLE_HEAD_ITEM,
  tableHeadBase: TABLE_HEAD_BASE,
  tableHeadScenario: TABLE_HEAD_SCENARIO,
  tableHeadChange: TABLE_HEAD_CHANGE,
  gradeChanged: GRADE_CHANGED,
  gradeUnchanged: GRADE_UNCHANGED,
  chipsHeading: CHIPS_HEADING,
  chipAdded: CHIP_ADDED,
  chipRemoved: CHIP_REMOVED,
  chipKept: CHIP_KEPT,
  editedPointsHeading: EDITED_POINTS_HEADING,
  sentValueLabel: SENT_VALUE_LABEL,
  whatifStatement: WHATIF_STATEMENT,
};

export const COPY_EN: Copy = {
  productDescriptor: "Simulated credit assessment",
  pageDescription: "Simulated credit assessment on illustrative profiles.",
  sourceFixtures: "Source: fixed illustrative data",
  sourceService: "Source: local scoring service",
  searchLabel: "Profile ID",
  settingsButton: "Settings",
  languageLegend: "Language",
  themeLegend: "Theme",
  themeLight: "Light",
  themeDark: "Dark",
  lookupHeading: "Profile lookup",
  profileHeading: "Profile result",
  profileListHeading: "Profile list",
  pageTitleNotFound: "Page not found",
  errorHeading: "Something went wrong",
  profileNotFoundHeading: "Profile not found",
  unreachableHeading: "Cannot reach the scoring service",
  notReadyHeading: "The scoring service is not ready",
  backToLookup: "Back to profile lookup",
  retryLabel: "Try again",
  loadingSentence: "Loading the profile result…",
  emptySentence: "No profile is selected. Choose an illustrative profile or enter a profile ID.",
  emptyListSentence: "There are no profiles to look up yet.",
  unreachableSentence: "The scoring service cannot be reached. Please try again in a few minutes.",
  notReadySentence: "The scoring service is starting or not ready yet. Please try again in a few minutes.",
  pageNotFoundSentence: "This page cannot be found.",
  systemFaultSentence: "The system ran into a problem while handling this request. Please try again later; if it still fails, tell the administrator.",
  assessmentRefusedSentence: "The system could not compute a simulated result for this profile.",
  whatifDisabledSentence: "What-if scenarios are not available for this profile yet.",
  rulesFailedSentence: "The what-if rules could not be loaded. Please try again.",
  refusedInputNotice: "The scenario could not run. Please see the message under each field.",
  noScenarioResult: "No scenario result yet",
  ledgerClippedSentence: "The score reached the limit of the score scale, so it is shown at that limit.",
  ledgerLimitExcludedSentence: "No simulated limit is shown for this profile.",
  simulatedBadge: "Simulated",
  demoDataBadge: "Illustrative data",
  footerStatement: "The score, grade and limit above are simulated results for research, not an official credit score, not a policy and not an offer of credit.",
  amountUnitNote: "CU: the currency unit of the source data, not converted.",
  warningLead: "Warning.",
  scoreLabel: "Simulated credit score",
  scoreUnit: "points",
  pointsUnit: "pts",
  amountUnit: "CU",
  gradeLabel: "Risk grade",
  limitLabel: "Simulated limit",
  explanationHeading: "Why this result",
  reasonsHeading: "Main reasons",
  directionRaisesRisk: "Raises risk",
  directionLowersRisk: "Lowers risk",
  directionNoEffect: "No effect",
  waterfallHeading: "From the base points to the simulated score",
  waterfallStartRow: "Base points",
  waterfallOthersRow: "Other factors (combined)",
  waterfallTotalRow: "Simulated score",
  waterfallNote: "This is an explanation of the model, not a cause.",
  waterfallHint: "The bars may not add up exactly to the simulated score because of rounding.",
  waterfallClippedNote: "The shown score reached the limit of the score scale, so it does not equal the sum of the bars.",
  readingSummary: "How to read the chart",
  readingBody: "The first bar shows the base points. Each next bar starts where the previous one stops and adds or subtracts the points of one factor.",
  gradeReading: "The risk grade is a relative rank by simulated score, not a validated level of risk.",
  whatifHeading: "Try a what-if scenario",
  baseValueLabel: "Base profile",
  baseValueMissing: "Not in the profile",
  comparisonCaption: "for comparison only",
  warningRangeLabel: "Common range",
  hardRangeLabel: "Accepted range",
  railBaseMark: "base",
  railTypedMark: "new",
  runLabel: "Run scenario",
  resultHeading: "Scenario result",
  tableHeadItem: "Item",
  tableHeadBase: "Base",
  tableHeadScenario: "Scenario",
  tableHeadChange: "Change",
  gradeChanged: "Grade changed",
  gradeUnchanged: "Grade unchanged",
  chipsHeading: "Changes in main reasons",
  chipAdded: "New",
  chipRemoved: "Dropped",
  chipKept: "Kept",
  editedPointsHeading: "Points of the edited fields",
  sentValueLabel: "Value sent",
  whatifStatement: "A scenario result is a simulated response of the model, not a cause. The system recommends no action.",
};

const COPY: Readonly<Record<Language, Copy>> = { vi: COPY_VI, en: COPY_EN };

export function copyFor(language: Language): Copy {
  return COPY[language];
}

// The English grade names, looked up by the served grade code.
export const GRADE_NAMES_EN: Readonly<Record<string, string>> = {
  G7: "Very low risk",
  G6: "Low risk",
  G5: "Fairly low risk",
  G4: "Medium risk",
  G3: "Fairly high risk",
  G2: "High risk",
  G1: "Very high risk",
};

// The grade name of the page language: the served Vietnamese name, or the English name of the served code; a code
// outside the English table gives no name (the code alone is shown).
export function gradeNameOf(grade: GradeInfo, language: Language): string | null {
  if (language === "vi") {
    return grade.name_vi;
  }
  return Object.hasOwn(GRADE_NAMES_EN, grade.code) ? GRADE_NAMES_EN[grade.code] ?? null : null;
}

// The label of a served field in the page language, and the name of its API field (for the fixture-mode path mark).
export function labelOf(labels: Labels, language: Language): string {
  return language === "en" ? labels.label_en : labels.label_vi_short;
}

export function labelField(language: Language): "label_en" | "label_vi_short" {
  return language === "en" ? "label_en" : "label_vi_short";
}
