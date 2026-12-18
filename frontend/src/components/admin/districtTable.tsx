'use client';

import Chip from '@/components/common/feedback/chip';
import type { TSafetyNet } from '@/types/region/TRegion';
import { cn } from '@/utils/cn';
import { findCenterDistrict } from '@/utils/region/findCenterDistrict';

type TDistrictTableProps = TSafetyNet & {
  selectedCode?: string;
  onSelect: (code: string) => void;
};

const HEAD = 'sticky top-0 bg-white px-3 py-2.5 font-semibold whitespace-nowrap xs:px-4';
const CELL = 'px-3 py-2 xs:px-4';

export default function DistrictTable({ districts, centers, selectedCode, onSelect }: TDistrictTableProps) {
  const sorted = [...districts].sort(
    (a, b) => a.counselingCenterCount - b.counselingCenterCount || b.nearest.distanceKm - a.nearest.distanceKm,
  );

  return (
    <table className="w-full text-body text-gray-900">
      <caption className="sr-only">서울 자치구별 상담소 수</caption>
      <thead>
        <tr className="text-left text-caption">
          <th className={HEAD}>지역</th>
          <th className={cn(HEAD, 'text-right')}>상담소 수</th>
          <th className={HEAD}>가장 가까운 상담소</th>
        </tr>
      </thead>
      <tbody>
        {sorted.map(({ code, name, counselingCenterCount, nearest }) => (
          <tr
            key={code}
            onClick={() => onSelect(code)}
            className={cn(
              'cursor-pointer border-t border-gray-200 hover:bg-gray-50',
              selectedCode === code && 'bg-pea-100 hover:bg-pea-100',
            )}
          >
            <td className={cn(CELL, 'whitespace-nowrap')}>
              <button type="button" aria-pressed={selectedCode === code} className="min-h-8 font-semibold underline">
                {name}
              </button>
            </td>
            <td className={cn(CELL, 'text-right whitespace-nowrap tabular-nums')}>
              {counselingCenterCount === 0 ? <Chip className="bg-gap-100">없음</Chip> : `${counselingCenterCount}곳`}
            </td>
            <td className={CELL}>
              {findCenterDistrict(nearest.id, { districts, centers })?.name} {nearest.distanceKm.toFixed(1)}km
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
