"use client";

import "../styles/globals.css";

// The error boundary of the root layout: it renders its own document, one sentence, no detail of the error.
export default function GlobalError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <html lang="vi">
      <body>
        <main className="page">
          <h1>Đã xảy ra sự cố</h1>
          <p role="alert">
            Hệ thống đang gặp sự cố khi xử lý yêu cầu này. Vui lòng thử lại sau; nếu vẫn lỗi, báo cho người quản trị.
          </p>
          <button type="button" onClick={() => reset()}>
            Thử lại
          </button>
        </main>
      </body>
    </html>
  );
}
