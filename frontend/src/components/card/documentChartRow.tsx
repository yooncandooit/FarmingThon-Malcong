export default function DocumentChartRow({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex border-t border-gray-200">
      <dt className="w-24 shrink-0 border-r border-gray-200 bg-pea-50 px-3 py-2.5 font-bold sm:w-36 sm:px-4">
        {label}
      </dt>
      <dd className="flex min-w-0 flex-1 flex-col items-start gap-1.5 px-3 py-2.5 sm:px-4">{children}</dd>
    </div>
  );
}
