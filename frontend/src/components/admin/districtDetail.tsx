import { ArrowLeft } from 'lucide-react';

import Button from '@/components/common/inputs/button';
import type { TDistrict, TSafetyNet } from '@/types/region/TRegion';
import { findCenterDistrict } from '@/utils/region/findCenterDistrict';

import CenterList from './centerList';
import NearestCenterGuide from './nearestCenterGuide';

type TDistrictDetailProps = TSafetyNet & { district: TDistrict; onBack: () => void };

export default function DistrictDetail({ district, districts, centers, onBack }: TDistrictDetailProps) {
  const inside = centers.filter((center) => center.districtCode === district.code);
  const nearest = centers.find((center) => center.id === district.nearest.id);

  return (
    <>
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-title-lg font-bold">{district.name}</h2>
        <Button variant="outline" size="sm" onClick={onBack}>
          <ArrowLeft size={16} aria-hidden />
          제안 모두 보기
        </Button>
      </div>
      {inside.length > 0 && <CenterList centers={inside} />}
      {inside.length === 0 && nearest && (
        <NearestCenterGuide
          district={district}
          center={nearest}
          centerDistrictName={findCenterDistrict(nearest.id, { districts, centers })?.name}
        />
      )}
    </>
  );
}
