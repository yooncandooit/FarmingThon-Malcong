import { useQuery } from '@tanstack/react-query';

import { getRegions } from '@/apis/region/region';
import { QUERY_KEYS } from '@/constants/querykeys/queryKeys';

export default function useRegions() {
  return useQuery({
    queryKey: QUERY_KEYS.GET_REGIONS,
    queryFn: ({ signal }) => getRegions(signal),
    staleTime: Infinity,
  });
}
