'use client';

import { useState } from 'react';
import { Polygon } from 'react-kakao-maps-sdk';

import seoulDistricts from '@/assets/map/seoulDistricts.json';

const PATHS = Object.fromEntries(
  Object.entries(seoulDistricts).map(([code, points]) => [code, points.map(([lat, lng]) => ({ lat, lng }))]),
);

const BORDER = '#7fa81a';
const TONE = {
  covered: { fill: '#c3ee4b', selectedBorder: '#4d7010', opacity: { base: 0.25, hovered: 0.45, selected: 0.65 } },
  empty: { fill: '#ffd400', selectedBorder: '#8a6a00', opacity: { base: 0.5, hovered: 0.65, selected: 0.8 } },
};

type TDistrictAreaProps = { code: string; isEmpty: boolean; isSelected: boolean; onSelect: (code: string) => void };

export default function DistrictArea({ code, isEmpty, isSelected, onSelect }: TDistrictAreaProps) {
  const [isHovered, setIsHovered] = useState(false);
  const { fill, selectedBorder, opacity } = isEmpty ? TONE.empty : TONE.covered;
  const restingOpacity = isHovered ? opacity.hovered : opacity.base;

  return (
    <Polygon
      path={PATHS[code]}
      fillColor={fill}
      fillOpacity={isSelected ? opacity.selected : restingOpacity}
      strokeColor={isSelected ? selectedBorder : BORDER}
      strokeWeight={isSelected ? 5 : 1.5}
      strokeOpacity={1}
      zIndex={isSelected ? 2 : 1}
      onClick={() => onSelect(code)}
      onMouseover={() => setIsHovered(true)}
      onMouseout={() => setIsHovered(false)}
    />
  );
}
