'use client';

import { useLayoutEffect, useState } from 'react';
import { Map as KakaoMapView, MapMarker, useKakaoLoader } from 'react-kakao-maps-sdk';

import { ENV } from '@/constants/env';
import type { TMapProps } from '@/types/map/TMap';
import { cn } from '@/utils/cn';

import MapFallback from './mapFallback';

export default function LoadedMap({
  center,
  places = [],
  level = 7,
  isWheelZoomable = true,
  className,
  children,
}: TMapProps) {
  const [loading, error] = useKakaoLoader({ appkey: ENV.KAKAO_JS_KEY, libraries: ['services'] });

  const [mapKey, setMapKey] = useState(0);
  useLayoutEffect(() => () => setMapKey((key) => key + 1), []);

  if (error) return <MapFallback className={className} message="지도를 불러오지 못했어요. 목록에서 확인해 주세요." />;
  if (loading) return <MapFallback className={className} message="지도를 불러오는 중이에요" />;

  return (
    <KakaoMapView
      key={mapKey}
      center={center}
      level={level}
      scrollwheel={isWheelZoomable}
      className={cn('h-80 w-full rounded-lg', className)}
    >
      {places.map((place) => (
        <MapMarker key={place.id} position={{ lat: place.lat, lng: place.lng }} title={place.name} />
      ))}
      {children}
    </KakaoMapView>
  );
}
