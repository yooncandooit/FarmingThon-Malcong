import type { TSafetyNet } from '@/types/region/TRegion';

export const findCenterDistrict = (centerId: string, { districts, centers }: TSafetyNet) => {
  const center = centers.find(({ id }) => id === centerId);
  return districts.find(({ code }) => code === center?.districtCode);
};
