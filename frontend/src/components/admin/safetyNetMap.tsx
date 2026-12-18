'use client';

import { CustomOverlayMap } from 'react-kakao-maps-sdk';

import KakaoMap from '@/components/map/kakaoMap';
import type { TSafetyNet } from '@/types/region/TRegion';

import DistrictArea from './districtArea';
import MapLegend from './mapLegend';
import MapPin from './mapPin';

type TSafetyNetMapProps = TSafetyNet & { selectedCode?: string; onSelect: (code: string) => void };

const SEOUL = { lat: 37.565, lng: 126.974 };

export default function SafetyNetMap({ districts, centers, selectedCode, onSelect }: TSafetyNetMapProps) {
  const isNarrow = typeof window !== 'undefined' && window.innerWidth < 640;

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-x-5 gap-y-1 px-4 py-3">
        <h2 className="text-title-lg font-bold">상담소 지도</h2>
        <MapLegend />
      </div>
      <KakaoMap
        center={SEOUL}
        level={isNarrow ? 10 : 9}
        isWheelZoomable={false}
        className="h-125 rounded-none xl:h-auto xl:min-h-0 xl:flex-1"
      >
        {districts.map(({ code, counselingCenterCount }) => (
          <DistrictArea
            key={code}
            code={code}
            isEmpty={counselingCenterCount === 0}
            isSelected={code === selectedCode}
            onSelect={onSelect}
          />
        ))}
        {centers.map((center) => (
          <CustomOverlayMap key={center.id} position={center} yAnchor={1} clickable>
            <div title={center.name} onClick={() => onSelect(center.districtCode)} className="cursor-pointer">
              <MapPin className="h-7" />
            </div>
          </CustomOverlayMap>
        ))}
      </KakaoMap>
    </>
  );
}
