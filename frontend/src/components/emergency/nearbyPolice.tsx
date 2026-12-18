import { MapPin } from 'lucide-react';

import KakaoMap from '@/components/map/kakaoMap';
import type { Place } from '@/types/api';

export default function NearbyPolice({ police }: { police: Place }) {
  return (
    <div className="flex flex-col gap-2">
      <p className="flex items-start gap-2 px-1 text-body text-gray-900">
        <MapPin size={18} aria-hidden className="mt-0.5 shrink-0" />
        <span>
          <strong className="block">{police.name}</strong>
          {police.address}
        </span>
      </p>
      <KakaoMap
        center={police}
        places={[{ id: 'police', ...police }]}
        level={4}
        isWheelZoomable={false}
        className="h-44"
      />
    </div>
  );
}
