import { Sparkles } from 'lucide-react';

export default function AiNotice() {
  return (
    <p className="flex items-center gap-1.5 text-caption text-gray-900">
      <Sparkles size={14} aria-hidden className="text-pea-600" />
      AI가 공공데이터로 정리한 안내예요. 최종 확인은 각 기관에서 해 주세요.
    </p>
  );
}
