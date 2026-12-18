import type { ConditionView } from '@/types/api';

const STATUS_LABEL: Record<ConditionView['status'], string> = {
  match: '이야기한 내용과 맞아요',
  mismatch: '이야기한 내용과 달라요',
  unknown: '확인이 필요해요',
};

export default function ConditionList({ conditions }: { conditions: ConditionView[] }) {
  return (
    <div className="flex flex-col gap-1.5">
      <h4 className="text-body font-bold text-gray-900">확인해 볼 조건</h4>
      <ul className="divide-y divide-gray-200 rounded-md border border-gray-200">
        {conditions.map(({ condId, text, status }) => (
          <li key={condId} className="px-3 py-2.5 text-body text-gray-900">
            {text}
            <span className="block text-caption font-semibold">{STATUS_LABEL[status]}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
