import Chip from '@/components/common/feedback/chip';
import type { TCounselingCenter } from '@/types/region/TRegion';

export default function CenterList({ centers }: { centers: TCounselingCenter[] }) {
  return (
    <>
      <p className="mt-1 text-body">상담소가 {centers.length}곳 있어요.</p>
      <ul className="mt-3 flex flex-col gap-3">
        {centers.map((center) => (
          <li key={center.id} className="border-t border-gray-200 pt-3 text-body">
            <p className="flex flex-wrap items-center gap-2 font-semibold">
              {center.name}
              <Chip>{center.kind}</Chip>
            </p>
            <p className="mt-1">{center.address}</p>
            <p className="tabular-nums">{center.phone}</p>
          </li>
        ))}
      </ul>
    </>
  );
}
