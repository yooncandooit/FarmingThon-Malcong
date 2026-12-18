import type { Metadata } from 'next';

import BenefitSummary from '@/components/portal/benefitSummary';
import BenefitTabs from '@/components/portal/benefitTabs';

export const metadata: Metadata = { title: { absolute: '주거급여 안내' } };

export default function HousingBenefitPage() {
  return (
    <>
      <h1 className="text-headline font-bold max-sm:text-display">복지서비스 안내</h1>
      <p className="mt-2 text-body">내 상황에 맞는 다양한 복지혜택을 찾을 수 있습니다.</p>
      <BenefitSummary />
      <BenefitTabs />
    </>
  );
}
