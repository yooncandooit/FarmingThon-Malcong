import { BENEFIT_SUMMARY, type TBenefitTab } from '@/constants/housingBenefit';
import { cn } from '@/utils/cn';

export default function BenefitPanel({ tab, labelId }: { tab: TBenefitTab; labelId: string }) {
  return (
    <div
      id="benefit-panel"
      role="tabpanel"
      aria-labelledby={labelId}
      className={cn(
        'flex flex-col gap-10 rounded-b-2xl border border-t-0 border-portal-200 px-10 py-12',
        'max-sm:gap-7 max-sm:px-5 max-sm:py-7',
      )}
    >
      {tab.sections.map(({ title, items }) => (
        <div key={title}>
          <h3 className="border-l-4 border-portal-600 pl-2 text-title leading-none font-bold">{title}</h3>
          <ul className="mt-5 flex list-square flex-col gap-3 pl-9 text-body max-sm:pl-5">
            {items.map(({ text, details }) => (
              <li key={text}>
                {text}
                {details && (
                  <ul className="mt-3 flex list-circle flex-col gap-2.5 pl-6">
                    {details.map((detail) => (
                      <li key={detail}>{detail}</li>
                    ))}
                  </ul>
                )}
              </li>
            ))}
          </ul>
        </div>
      ))}
      <p className="text-caption">{BENEFIT_SUMMARY.source}. 지원 여부는 주민센터에서 최종 확인합니다.</p>
    </div>
  );
}
