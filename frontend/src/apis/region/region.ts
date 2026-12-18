import axiosInstance from '@/apis/axiosInstance';
import { ENV } from '@/constants/env';
import type { PlacesResponse, RegionsResponse } from '@/types/api';
import type { TRegion } from '@/types/region/TRegion';

const loadMock = () => import('@/mocks/mockRegions');

export const getRegions = async (signal?: AbortSignal): Promise<RegionsResponse> => {
  if (ENV.USE_MOCK) return (await loadMock()).mockRegions;
  return (await axiosInstance.get<RegionsResponse>('/api/regions', { signal })).data;
};

export const getPlaces = async ({ guCode, dongCode }: TRegion, signal?: AbortSignal): Promise<PlacesResponse> => {
  if (ENV.USE_MOCK) return (await loadMock()).mockPlaces(dongCode);
  const params = { gu: guCode, dong: dongCode };
  return (await axiosInstance.get<PlacesResponse>('/api/places', { params, signal })).data;
};
