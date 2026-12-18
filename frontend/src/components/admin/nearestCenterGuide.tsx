import type { TCounselingCenter, TDistrict } from '@/types/region/TRegion';
import { needsVisit } from '@/utils/region/needsVisit';

type TNearestCenterGuideProps = { district: TDistrict; center: TCounselingCenter; centerDistrictName?: string };

export default function NearestCenterGuide({ district, center, centerDistrictName }: TNearestCenterGuideProps) {
  return (
    <>
      <p className="mt-1 text-body">
        이 목록에는 상담소가 없어요. 구청에서 가장 가까운 곳은 {centerDistrictName}의 {center.name}이고, 직선거리로 약{' '}
        {district.nearest.distanceKm.toFixed(1)}km예요.
      </p>
      <div className="mt-4 rounded-md bg-pea-100 p-4">
        <h3 className="text-body-lg font-bold">이렇게 검토해 보세요</h3>
        <p className="mt-1 text-body">
          {needsVisit(district) ? (
            <>가까운 상담소가 멀어서, 상담사가 {district.name}로 찾아가는 상담을 먼저 검토해 보세요.</>
          ) : (
            <>
              {centerDistrictName}와 협력해 {district.name} 주민도 이 상담소를 이용할 수 있는지 먼저 확인해 보세요.
            </>
          )}
        </p>
        <p className="mt-2 text-body">상담소마다 상담하는 대상이 달라서, 먼저 전화로 확인하는 게 좋아요.</p>
        <p className="mt-2 text-body font-semibold tabular-nums">
          {center.name} <span className="whitespace-nowrap">{center.phone}</span>
        </p>
      </div>
    </>
  );
}
