type TDocumentChartSectionProps = { title: string; description?: string; children: React.ReactNode };

export default function DocumentChartSection({ title, description, children }: TDocumentChartSectionProps) {
  return (
    <section className="border-t border-gray-300 first-of-type:border-t-0">
      <h4 className="bg-pea-200 px-3 py-2 font-bold sm:px-4">{title}</h4>
      {description && <p className="border-b border-gray-200 px-3 py-2.5 sm:px-4">{description}</p>}
      {children}
    </section>
  );
}
