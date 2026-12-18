'use client';

import { ENV } from '@/constants/env';
import type { TMapProps } from '@/types/map/TMap';

import LoadedMap from './loadedMap';
import MapFallback from './mapFallback';

export default function KakaoMap(props: TMapProps) {
  if (!ENV.KAKAO_JS_KEY) {
    return <MapFallback className={props.className} message="카카오 지도 키를 넣으면 여기에 지도가 보여요." />;
  }
  return <LoadedMap {...props} />;
}
