import { BENEFIT_SUMMARY } from '@/constants/housingBenefit';
import { cn } from '@/utils/cn';

import BenefitFacts from './benefitFacts';

export default function BenefitSummary() {
  const { name, tags, description, department } = BENEFIT_SUMMARY;

  return (
    <section className="mt-12 rounded-sm rounded-br-2xl border border-portal-200 p-10 max-sm:mt-6 max-sm:p-5">
      <ul className="flex flex-wrap gap-1.5">
        {tags.map((tag) => (
          <li
            key={tag}
            className={cn(
              'rounded-full border border-portal-600 px-3.5 py-1 text-body font-semibold text-portal-600',
              'max-sm:px-2.5 max-sm:text-caption',
            )}
          >
            {tag}
          </li>
        ))}
      </ul>

      <h2 className="mt-7 text-display font-bold max-sm:mt-4 max-sm:text-title-lg">{name}</h2>
      <p className="mt-9 text-body max-sm:mt-4">{description}</p>
      <p className="mt-6 text-body font-semibold max-sm:mt-4">
        <span className="mr-3 text-portal-600">담당부처</span>
        {department}
      </p>

      <BenefitFacts />
    </section>
  );
}
