import { BENEFIT_SUMMARY } from '@/constants/housingBenefit';

export default function PortalFooter() {
  return (
    <footer className="border-t border-portal-200 bg-portal-100 text-caption">
      <p className="mx-auto max-w-portal px-4 pt-8 pb-36">
        말콩을 보여 주기 위해 만든 가상 화면입니다.
        <br />
        {BENEFIT_SUMMARY.source}
      </p>
    </footer>
  );
}
