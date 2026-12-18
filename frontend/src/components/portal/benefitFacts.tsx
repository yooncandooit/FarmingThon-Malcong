import { BENEFIT_SUMMARY } from '@/constants/housingBenefit';

export default function BenefitFacts() {
  return (
    <dl className="mt-3 grid grid-cols-4 border-y border-portal-200 text-center text-body max-sm:grid-cols-2">
      {BENEFIT_SUMMARY.facts.map(({ label, value }) => (
        <div key={label} className="border-portal-200 not-first:border-l max-sm:odd:border-l-0">
          <dt className="border-b border-portal-200 bg-portal-50 py-3 font-semibold text-portal-600 max-sm:py-2">
            {label}
          </dt>
          <dd className="py-3.5 font-semibold max-sm:py-2.5">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
