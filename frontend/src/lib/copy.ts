import type { CodeRecord, Side } from "./api-types";

// The screen sentences of the UI/UX contract, keyed by code. A code with no sentence of its own takes the
// sentence of its class, the class read from /codes; only a code absent from /codes takes the fallback. A raw
// code is never part of a sentence.

export interface SentenceValues {
  // label_vi_short of the record's field, when it can be found.
  readonly field?: string;
  // label_vi_short of the base field of the cross-field rule whose code equals the warning code.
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
    ? `${v.field} nằm ngoài khoảng thường gặp (${v.a} – ${v.b}). Kết quả vẫn được tính nhưng kém tin cậy hơn, vì mô hình ít gặp giá trị như vậy.`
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

const SYSTEM_FAULT_CLASSES: readonly string[] = ["input", "base row", "base row, Development", "API layer"];

// codeClass is the class of the record's code in /codes, or undefined when /codes does not hold the code.
export function sentenceFor(
  record: CodeRecord,
  codeClass: string | undefined,
  values: SentenceValues,
  crossFieldCodes: readonly string[],
): string {
  if (codeClass === undefined) {
    return crossFieldCodes.includes(record.code) ? crossField(values) : FALLBACK_SENTENCE;
  }
  const own = OWN_SENTENCES[record.code];
  if (own !== undefined) {
    return own(values, record.side);
  }
  if (codeClass === "warning" && crossFieldCodes.includes(record.code)) {
    return crossField(values);
  }
  if (codeClass === "evaluation") {
    return record.side === null
      ? "Hệ thống không tính được kết quả cho hồ sơ này."
      : `Hệ thống không tính được kết quả cho ${sideWord(record.side)} của hồ sơ này.`;
  }
  if (codeClass === "start") {
    return NOT_READY_SENTENCE;
  }
  return SYSTEM_FAULT_CLASSES.includes(codeClass) ? SYSTEM_FAULT_SENTENCE : FALLBACK_SENTENCE;
}

// Interface texts of the UI/UX contract (sections 4, 5, 7.1, 8, 9.8 and 10), printed as written.
export const PRODUCT_BRAND = "CREDIT09";
export const PRODUCT_DESCRIPTOR = "Thẩm định tín dụng mô phỏng";
export const SOURCE_FIXTURES = "Nguồn: dữ liệu minh hoạ cố định";
export const SOURCE_SERVICE = "Nguồn: dịch vụ chấm điểm cục bộ";
export const SEARCH_LABEL = "Mã hồ sơ";
export const THEME_TOGGLE_LABEL = "Đổi giao diện sáng / tối";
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

// S2 texts: the ledger, the reasons and the waterfall (UI/UX sections 5, 6, 9.8 and 10).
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

// S3 texts: the What-if panel and its result (UI/UX sections 5, 6, 7.1, 9.8 and 10).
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
