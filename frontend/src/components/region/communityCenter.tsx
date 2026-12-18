'use client';

import { useState } from 'react';

import Button from '@/components/common/inputs/button';
import { useSessionStore } from '@/stores/sessionStore';

import CenterInfo from './centerInfo';
import RegionPicker from './regionPicker';

export default function CommunityCenter() {
  const region = useSessionStore((state) => state.region);
  const setRegion = useSessionStore((state) => state.setRegion);
  const [isPicking, setIsPicking] = useState(false);

  return (
    <div className="flex flex-col gap-3 border-t border-gray-200 px-3 py-3 sm:px-4">
      {region && !isPicking ? (
        <>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="font-bold">{region.name}</p>
            <Button size="sm" variant="outline" onClick={() => setIsPicking(true)}>
              지역 바꾸기
            </Button>
          </div>
          <CenterInfo region={region} />
        </>
      ) : (
        <>
          <div>
            <p className="font-bold">어느 주민센터로 가면 되나요?</p>
            <p>주민등록된 주소의 구와 동을 고르면 찾아 드려요. 고른 지역은 저장하지 않아요.</p>
          </div>
          <RegionPicker
            region={region}
            onPick={(next) => {
              setRegion(next);
              setIsPicking(false);
            }}
          />
        </>
      )}
    </div>
  );
}
