import AdminNav from './adminNav';

export default function AdminShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex flex-1 flex-col xl:h-dvh xl:min-h-190 xl:flex-none">
      <header className="border-b border-gray-200 bg-white">
        <div className="flex min-h-14 flex-wrap items-center gap-x-6 gap-y-2 px-6 py-2">
          <p className="text-title font-bold text-gray-900">말콩 지역 안전망 현황</p>
          <AdminNav className="sm:ml-auto" />
        </div>
      </header>
      <main className="min-h-0 w-full flex-1 px-6 py-4">{children}</main>
    </div>
  );
}
