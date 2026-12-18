type TMapPlace = { id: string; name: string; lat: number; lng: number };

export type TMapProps = {
  center: { lat: number; lng: number };
  places?: TMapPlace[];
  level?: number;
  isWheelZoomable?: boolean;
  className?: string;
  children?: React.ReactNode;
};
