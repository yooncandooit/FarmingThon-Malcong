import data from '@/assets/map/seoulRegions.json';
import type { Place, PlacesResponse, RegionsResponse } from '@/types/api';

export const mockRegions: RegionsResponse = data.regions;

const centers: Record<string, Place | undefined> = data.centers;

export const mockPlaces = (dongCode: string): PlacesResponse => {
  const center = centers[dongCode] ?? null;
  return { center, policeStations: [], sources: center ? [data.centerSource] : [] };
};
