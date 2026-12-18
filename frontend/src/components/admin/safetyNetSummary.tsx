import type { TSafetyNet } from '@/types/region/TRegion';
import { needsVisit, VISIT_KM } from '@/utils/region/needsVisit';

export default function SafetyNetSummary({ districts, centers }: TSafetyNet) {
  const empty = districts.filter((district) => district.counselingCenterCount === 0);
  const farthest = empty.reduce<(typeof empty)[number] | undefined>(
    (far, district) => (far && far.nearest.distanceKm >= district.nearest.distanceKm ? far : district),
    undefined,
  );
  const countKind = (kind: string) => centers.filter((center) => center.kind === kind).length;

  const stats = [
    {
      label: '공개된 상담소',
      value: `${centers.length}곳`,
      note: `가정폭력 ${countKind('가정폭력')}곳, 성폭력 ${countKind('성폭력')}곳`,
    },
    {
      label: '찾아가는 상담을 검토할 구',
      value: `${empty.filter(needsVisit).length}곳`,
      note: `상담소가 없고 ${VISIT_KM}km 이상 떨어진 구`,
    },
    {
      label: '상담소가 가장 먼 구',
      value: farthest?.name ?? '없음',
      note: farthest ? `가까운 곳까지 ${farthest.nearest.distanceKm.toFixed(1)}km` : '모든 구에 있어요',
    },
  ];

  return (
    <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
      <div>
        <h1 className="text-display font-bold">
          서울 {districts.length}개 구 중 {empty.length}곳에는 상담소가 없어요
        </h1>
        <p className="mt-1 text-body">
          지자체 담당자가 찾아가는 상담이나 옆 구와의 협력이 먼저 필요한 곳을 찾는 화면이에요.
        </p>
      </div>
      <dl className="grid gap-3 sm:grid-cols-3">
        {stats.map(({ label, value, note }) => (
          <div key={label} className="rounded-lg border border-gray-200 bg-white px-4 py-2.5">
            <dt className="text-caption font-semibold whitespace-nowrap">{label}</dt>
            <dd>
              <p className="text-title-lg font-bold">{value}</p>
              <p className="text-caption whitespace-nowrap">{note}</p>
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
