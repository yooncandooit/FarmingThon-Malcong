import { useQuery } from '@tanstack/react-query';

import { getPlaces } from '@/apis/region/region';
import { QUERY_KEYS } from '@/constants/querykeys/queryKeys';
import type { TRegion } from '@/types/region/TRegion';

export default function usePlaces(region: TRegion, enabled = true) {
  return useQuery({
    queryKey: QUERY_KEYS.GET_PLACES(region.dongCode),
    queryFn: ({ signal }) => getPlaces(region, signal),
    gcTime: 0,
    enabled,
  });
}
