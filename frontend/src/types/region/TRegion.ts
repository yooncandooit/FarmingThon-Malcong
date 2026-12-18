export type TDistrict = {
  code: string;
  name: string;
  counselingCenterCount: number;
  nearest: { id: string; distanceKm: number };
};

export type TCounselingCenter = {
  id: string;
  name: string;
  kind: '가정폭력' | '성폭력';
  districtCode: string;
  address: string;
  phone: string;
  lat: number;
  lng: number;
};

export type TSafetyNet = { districts: TDistrict[]; centers: TCounselingCenter[] };

export type TRegion = { guCode: string; dongCode: string; name: string };
