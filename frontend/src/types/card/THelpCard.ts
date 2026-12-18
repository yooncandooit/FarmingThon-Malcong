import type { ConditionView } from '@/types/api';
import type { TSource } from '@/types/common';

export type THelpCardKind = 'support' | 'place';

export type THelpCard = {
  id: string;
  kind: THelpCardKind;
  serviceId?: string;
  title: string;
  summary?: string;
  nextAction: string;
  contact?: { name: string; phone: string };
  reason?: string;
  conditions?: ConditionView[];
  distanceKm?: number;
  location?: { lat: number; lng: number };
  verifyAt: string;
  source: TSource;
};
