'use client';

import { useRef, useState } from 'react';

import type { TSafetyNet } from '@/types/region/TRegion';
import { cn } from '@/utils/cn';

import DistrictDetail from './districtDetail';
import DistrictSuggestions from './districtSuggestions';
import DistrictTable from './districtTable';
import SafetyNetMap from './safetyNetMap';
import SafetyNetSource from './safetyNetSource';
import SafetyNetSummary from './safetyNetSummary';

const PANEL = 'min-w-0 rounded-lg border border-gray-200 bg-white xl:min-h-0';

export default function SafetyNetBoard({ districts, centers }: TSafetyNet) {
  const [selectedCode, setSelectedCode] = useState<string>();
  const panelRef = useRef<HTMLElement>(null);

  const selected = districts.find((district) => district.code === selectedCode);

  const selectDistrict = (code?: string) => {
    setSelectedCode(code);
    panelRef.current?.scrollTo({ top: 0 });
    panelRef.current?.scrollIntoView({ block: 'nearest' });
  };

  const selectInPanel = (code?: string) => {
    selectDistrict(code);
    panelRef.current?.focus({ preventScroll: true });
  };

  return (
    <div className="flex flex-col gap-4 text-gray-900 xl:h-full">
      <SafetyNetSummary districts={districts} centers={centers} />

      <div
        className={cn(
          'grid gap-4 lg:grid-cols-2 xl:min-h-0 xl:flex-1',
          'xl:grid-cols-[minmax(620px,1.6fr)_minmax(0,1fr)_minmax(0,1fr)] xl:grid-rows-[minmax(0,1fr)]',
        )}
      >
        <section aria-label="상담소 지도" className={`${PANEL} flex flex-col overflow-hidden max-xl:lg:col-span-2`}>
          <SafetyNetMap districts={districts} centers={centers} selectedCode={selectedCode} onSelect={selectDistrict} />
        </section>

        <section
          ref={panelRef}
          tabIndex={-1}
          aria-label="구별 제안"
          aria-live="polite"
          className={`${PANEL} p-5 outline-none xl:overflow-y-auto`}
        >
          {selected ? (
            <DistrictDetail
              district={selected}
              districts={districts}
              centers={centers}
              onBack={() => selectInPanel(undefined)}
            />
          ) : (
            <DistrictSuggestions districts={districts} centers={centers} onSelect={selectInPanel} />
          )}
        </section>

        <section className={`${PANEL} flex flex-col`}>
          <div className="px-3 pt-5 pb-3 xs:px-4">
            <h2 className="text-title-lg font-bold">구마다 상담소가 몇 곳 있나요?</h2>
            <p className="mt-1 text-body">상담소가 없는 구부터, 먼 순서로 보여요.</p>
          </div>
          <div className="overflow-auto xl:min-h-0">
            <DistrictTable
              districts={districts}
              centers={centers}
              selectedCode={selectedCode}
              onSelect={selectDistrict}
            />
          </div>
        </section>
      </div>

      <SafetyNetSource />
    </div>
  );
}
