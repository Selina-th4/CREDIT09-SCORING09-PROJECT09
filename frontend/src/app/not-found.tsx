import Link from "next/link";

export default function NotFound() {
  return (
    <main className="page">
      <h1>Không tìm thấy trang này.</h1>
      <p>
        <Link href="/">Về trang tra cứu</Link>
      </p>
    </main>
  );
}
