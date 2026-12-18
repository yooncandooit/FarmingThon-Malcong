import { MapPin } from 'lucide-react';

import Chip from '@/components/common/feedback/chip';

export default function DistanceChip({ km }: { km: number }) {
  return (
    <Chip tone="outline">
      <MapPin size={12} aria-hidden />
      {km.toFixed(1)}km
    </Chip>
  );
}
