'use client';

import SourceTag from '@/components/card/sourceTag';
import LoadError from '@/components/common/feedback/loadError';
import KakaoMap from '@/components/map/kakaoMap';
import usePlaces from '@/hooks/region/usePlaces';
import type { TRegion } from '@/types/region/TRegion';

export default function CenterInfo({ region }: { region: TRegion }) {
  const { data, isError, isFetching, refetch } = usePlaces(region);

  if (!data) {
    return isError && !isFetching ? (
      <LoadError message="주민센터를 불러오지 못했어요." onRetry={() => refetch()} />
    ) : (
      <p role="status">주민센터를 찾는 중이에요.</p>
    );
  }

  const { center, sources } = data;
  if (!center) {
    return <p role="status">이 동의 주민센터 위치는 아직 확인하지 못했어요. 주소지 동 주민센터로 가면 돼요.</p>;
  }

  return (
    <>
      <p role="status">
        <strong className="block">{center.name}</strong>
        {center.address}
      </p>
      <KakaoMap center={center} places={[{ id: region.dongCode, ...center }]} level={4} className="h-56 w-full" />
      {sources[0] && <SourceTag source={sources[0]} />}
    </>
  );
}
