import type { TCrisisKind } from '@/constants/emergency';
import type { TChatMessage } from '@/types/chat/TChat';

const COMFORT_TEXT = {
  first:
    '그런 마음이 들 만큼 많이 힘드셨겠어요. 말해 줘서 고마워요. ' +
    '지금 바로 사람과 이야기할 수 있는 곳을 알려 드릴게요. 저도 여기서 계속 듣고 있을게요.',
  again:
    '지금도 많이 힘드시군요. 다시 말해 줘서 고마워요. 이 마음을 혼자 안고 있지 않았으면 해요. ' +
    '아래 번호로 이야기해 보고, 저와도 계속 이야기해요.',
};

export const makeCrisisReply = (kind: TCrisisKind, messages: TChatMessage[]): Omit<TChatMessage, 'id'> => {
  if (kind !== 'selfharm') return { role: 'assistant', text: '', emergency: kind };

  const isAgain = messages.some((message) => message.emergency === 'selfharm');
  return {
    role: 'assistant',
    text: isAgain ? COMFORT_TEXT.again : COMFORT_TEXT.first,
    quickReplies: ['더 이야기하고 싶어요', '말하기 어려워요'],
    emergency: kind,
  };
};
