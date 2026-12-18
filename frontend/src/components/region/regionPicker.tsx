'use client';

import { useState } from 'react';

import LoadError from '@/components/common/feedback/loadError';
import Button from '@/components/common/inputs/button';
import useRegions from '@/hooks/region/useRegions';
import type { TRegion } from '@/types/region/TRegion';

import RegionSelect from './regionSelect';

type TRegionPickerProps = { region: TRegion | null; onPick: (region: TRegion) => void };

export default function RegionPicker({ region, onPick }: TRegionPickerProps) {
  const { data, isError, isFetching, refetch } = useRegions();
  const [guCode, setGuCode] = useState(region?.guCode ?? '');
  const [dongCode, setDongCode] = useState(region?.dongCode ?? '');

  if (!data) {
    return isError && !isFetching ? (
      <LoadError message="구와 동 목록을 불러오지 못했어요." onRetry={() => refetch()} />
    ) : (
      <p role="status">구와 동 목록을 불러오는 중이에요.</p>
    );
  }

  const gu = data.gus.find(({ code }) => code === guCode);
  const dong = gu?.dongs.find(({ code }) => code === dongCode);

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        if (gu && dong) onPick({ guCode, dongCode, name: `${gu.name} ${dong.name}` });
      }}
      className="flex flex-col gap-3"
    >
      <div className="grid grid-cols-2 gap-2">
        <RegionSelect
          label="구"
          value={guCode}
          options={data.gus}
          onChange={(code) => {
            setGuCode(code);
            setDongCode('');
          }}
        />
        <RegionSelect label="동" value={dongCode} options={gu?.dongs ?? []} disabled={!gu} onChange={setDongCode} />
      </div>
      <Button type="submit" fullWidth disabled={!dong}>
        주민센터 찾기
      </Button>
    </form>
  );
}
