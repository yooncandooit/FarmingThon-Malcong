export const QUERY_KEYS = {
  GET_REGIONS: ['regions', 'dongs'] as const,
  GET_PLACES: (dongCode: string) => ['regions', 'places', dongCode] as const,
};
