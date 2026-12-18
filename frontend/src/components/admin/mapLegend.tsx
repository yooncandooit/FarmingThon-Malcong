import MapPin from './mapPin';

export default function MapLegend() {
  return (
    <ul className="flex flex-wrap gap-x-5 gap-y-1 text-caption">
      <li className="flex items-center gap-1.5">
        <MapPin className="h-4" />
        상담소
      </li>
      <li className="flex items-center gap-1.5">
        <span aria-hidden className="size-3.5 rounded-[3px] border border-pea-600 bg-pea-200" />
        상담소가 있는 구
      </li>
      <li className="flex items-center gap-1.5">
        <span aria-hidden className="size-3.5 rounded-[3px] border border-pea-600 bg-gap-100" />
        상담소가 없는 구
      </li>
    </ul>
  );
}
