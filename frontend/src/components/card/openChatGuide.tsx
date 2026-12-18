import { ExternalLink } from 'lucide-react';

import { OPEN_CHAT_HOURS, OPEN_CHAT_LABEL } from '@/constants/card';
import { cn } from '@/utils/cn';

type TOpenChatGuideProps = { url: string; willCopy: boolean; onOpen: () => void };

export default function OpenChatGuide({ url, willCopy, onOpen }: TOpenChatGuideProps) {
  return (
    <div className="flex flex-col gap-2 border-t border-gray-200 pt-4">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <a
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          onClick={onOpen}
          className={cn(
            'flex min-h-12 flex-auto items-center justify-center gap-2 rounded-md bg-pea-400 px-4 py-2',
            'text-body-lg font-semibold hover:bg-pea-500',
          )}
        >
          {OPEN_CHAT_LABEL}
          <ExternalLink size={18} aria-hidden className="shrink-0" />
          <span className="sr-only">새 창</span>
        </a>
        <p className="text-body font-medium">{OPEN_CHAT_HOURS}</p>
      </div>
      <ul className="flex list-disc flex-col gap-1 pl-5 text-body">
        <li>
          {willCopy && '누르면 문장을 복사하고 새 창을 열어요. 채팅 창에 직접 붙여 넣어 주세요. '}
          자동으로 보내지 않아요.
        </li>
        {willCopy && <li>말콩으로 돌아오면 복사한 문장을 지워요. 키보드의 복사 기록에는 남을 수 있어요.</li>}
        <li>채팅 전에 성별과 지역을 먼저 골라요. 3분 동안 글이 없으면 채팅이 끝날 수 있어요.</li>
        <li>새 창에는 상담 누리집 이름이 보여요. 옆에 누가 있다면 화면을 먼저 살펴 주세요.</li>
      </ul>
    </div>
  );
}
