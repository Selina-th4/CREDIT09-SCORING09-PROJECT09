export default async function ProfilePage({ params }: { params: Promise<{ id: string }> }) {
  await params;
  return (
    <main className="page">
      <h1>Kết quả hồ sơ</h1>
    </main>
  );
}
