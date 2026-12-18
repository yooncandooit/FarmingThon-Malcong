import type { TReplyHint } from '@/types/chat/TChat';

export type TTalkReply = TReplyHint & { text: string };

export const simpleReply = (message: string): TTalkReply | null => {
  if (/말하기\s*(어려|힘들)/.test(message)) {
    return {
      text: '괜찮아요. 말하고 싶은 만큼만 이야기해도 돼요. 지금 가장 필요한 건 무엇에 가까운가요?',
      quickReplies: ['생활비가 걱정돼요', '지낼 곳이 걱정돼요', '가족 때문에 힘들어요'],
    };
  }
  if (/(고마|감사)/.test(message)) {
    return {
      text: '이야기해 줘서 제가 더 고마워요. 받은 카드는 위쪽 카드 모아보기에서 다시 볼 수 있어요.',
    };
  }
  return null;
};

export const comfortReply = (message: string): TTalkReply => {
  if (/말하기\s*(어려|힘들)/.test(message)) {
    return {
      text: '괜찮아요. 지금 다 말하지 않아도 돼요. 여기 있을 테니 말하고 싶어질 때 천천히 적어 주세요.',
    };
  }
  if (/더\s*이야기/.test(message)) {
    return {
      text: '네, 듣고 있을게요. 요즘 무엇이 가장 힘들었는지 편한 만큼만 들려주세요.',
      quickReplies: ['생활비가 걱정돼요', '가족 때문에 힘들어요', '말하기 어려워요'],
    };
  }
  return {
    text: '이야기해 줘서 고마워요. 그동안 혼자 견디느라 많이 지치셨겠어요. 어떤 일이 있었는지 조금 더 들려줄래요?',
    quickReplies: ['더 이야기하고 싶어요', '말하기 어려워요'],
  };
};
