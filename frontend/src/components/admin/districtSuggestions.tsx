import { ChevronRight } from 'lucide-react';

import type { TSafetyNet } from '@/types/region/TRegion';
import { cn } from '@/utils/cn';
import { findCenterDistrict } from '@/utils/region/findCenterDistrict';
import { needsVisit, VISIT_KM } from '@/utils/region/needsVisit';

type TDistrictSuggestionsProps = TSafetyNet & { onSelect: (code: string) => void };

export default function DistrictSuggestions({ districts, centers, onSelect }: TDistrictSuggestionsProps) {
  const empty = districts
    .filter((district) => district.counselingCenterCount === 0)
    .sort((a, b) => b.nearest.distanceKm - a.nearest.distanceKm);

  const groups = [
    {
      title: '찾아가는 상담을 검토해 보세요',
      reason: `가장 가까운 상담소도 ${VISIT_KM}km 이상 떨어져 있어요.`,
      items: empty.filter(needsVisit),
    },
    {
      title: '옆 구와 협력을 검토해 보세요',
      reason: `${VISIT_KM}km 안에 다른 구의 상담소가 있어요.`,
      items: empty.filter((district) => !needsVisit(district)),
    },
  ];

  return (
    <>
      <h2 className="text-title-lg font-bold">먼저 챙겨 볼 곳</h2>
      {groups
        .filter(({ items }) => items.length > 0)
        .map(({ title, reason, items }) => (
          <div key={title} className="mt-4">
            <h3 className="text-body-lg font-bold">{title}</h3>
            <p className="text-body">{reason}</p>
            <ul className="mt-2 flex flex-col gap-1.5">
              {items.map((district) => (
                <li key={district.code}>
                  <button
                    type="button"
                    onClick={() => onSelect(district.code)}
                    className={cn(
                      'flex min-h-10 w-full items-center gap-2 rounded-md border border-gray-200 px-3 text-left',
                      'text-body hover:bg-gray-50',
                    )}
                  >
                    <span className="font-bold">{district.name}</span>
                    <span className="ml-auto tabular-nums">
                      {findCenterDistrict(district.nearest.id, { districts, centers })?.name} 상담소{' '}
                      {district.nearest.distanceKm.toFixed(1)}km
                    </span>
                    <ChevronRight size={16} aria-hidden className="shrink-0" />
                  </button>
                </li>
              ))}
            </ul>
          </div>
        ))}
      <p className="mt-4 text-caption">
        거리만 보고 나눈 제안이에요. 인구와 이용 건수는 아직 넣지 않았으니 함께 확인해 주세요.
      </p>
    </>
  );
}
