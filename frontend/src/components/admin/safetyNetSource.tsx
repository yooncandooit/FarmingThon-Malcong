export default function SafetyNetSource() {
  return (
    <div className="text-caption">
      <p>
        출처: 서울 열린데이터광장 성폭력상담소 목록(2025-02-19 기준), 서울시 복지 누리집 가정폭력상담소 목록(2026-04-21
        수정), 2026-12-18 확인. 구 경계와 구청 위치:{' '}
        <a
          href="https://www.openstreetmap.org/copyright"
          target="_blank"
          rel="noopener noreferrer"
          className="underline"
        >
          OpenStreetMap 기여자
        </a>
      </p>
      <p>다른 종류의 기관은 빠져 있어요. 거리는 구청에서 잰 직선거리라 실제로 가는 길은 더 멀 수 있어요.</p>
    </div>
  );
}
