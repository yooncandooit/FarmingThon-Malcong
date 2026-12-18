import type { TDistrict } from '@/types/region/TRegion';

export const VISIT_KM = 3;

export const needsVisit = (district: TDistrict) => district.nearest.distanceKm >= VISIT_KM;
