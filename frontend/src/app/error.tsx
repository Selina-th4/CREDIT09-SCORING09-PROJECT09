"use client";

// The error boundary of the pages: one sentence, no detail of the error is shown.
export default function PageError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <main className="page">
      <h1>Đã xảy ra sự cố</h1>
      <p role="alert">
        Hệ thống đang gặp sự cố khi xử lý yêu cầu này. Vui lòng thử lại sau; nếu vẫn lỗi, báo cho người quản trị.
      </p>
      <button type="button" onClick={() => reset()}>
        Thử lại
      </button>
    </main>
  );
}
