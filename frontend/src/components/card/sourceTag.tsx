import type { TSource } from '@/types/common';

export default function SourceTag({ source, verifyAt }: { source: TSource; verifyAt?: string }) {
  return (
    <div className="text-caption text-gray-900">
      <p>
        출처 {source.name}, {source.checkedAt} 확인
      </p>
      {verifyAt && <p>최종 확인은 {verifyAt}에서 해 주세요</p>}
    </div>
  );
}
