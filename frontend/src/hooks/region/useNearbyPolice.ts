import { useSessionStore } from '@/stores/sessionStore';
import type { TRegion } from '@/types/region/TRegion';

import usePlaces from './usePlaces';

const NO_REGION: TRegion = { guCode: '', dongCode: '', name: '' };

export default function useNearbyPolice(isNeeded: boolean) {
  const region = useSessionStore((state) => state.region);
  return usePlaces(region ?? NO_REGION, isNeeded && region !== null).data?.policeStations[0];
}
