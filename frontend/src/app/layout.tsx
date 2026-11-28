import type { Metadata } from "next";
import type { ReactNode } from "react";

import "../styles/globals.css";

export const metadata: Metadata = {
  title: "CREDIT09 · Thẩm định tín dụng mô phỏng",
  description: "Thẩm định tín dụng mô phỏng trên hồ sơ minh hoạ.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="vi">
      <body>{children}</body>
    </html>
  );
}
