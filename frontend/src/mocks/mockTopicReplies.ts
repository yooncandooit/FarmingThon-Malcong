import {
  CARD_EMERGENCY_HOUSING,
  CARD_EMERGENCY_LIVELIHOOD,
  CARD_EMERGENCY_MEDICAL,
  CARD_FREE_LEGAL,
  CARD_HOUSING_BENEFIT,
  CARD_LIVELIHOOD_BENEFIT,
  CARD_RECOVERY_MEDICAL,
  CARD_SUPPORT_CONNECT,
  CARD_WELFARE_CENTER,
  CARD_YOUTH_RENT,
} from '@/mocks/mockCards';
import { cannotCall } from '@/mocks/mockSafetyCard';
import type { THelpCard } from '@/types/card/THelpCard';
import type { TAgent, TReplyHint } from '@/types/chat/TChat';

import { type TTopic } from './mockTopics';

const heardCard = (card: THelpCard, heard: string): THelpCard => ({
  ...card,
  reason: `“${heard}”라는 말을 듣고 확인해 볼 지원을 찾았어요.`,
});

type TTopicReply = { agent?: TAgent; text: string; hint?: TReplyHint; supports?: THelpCard[] };
type TTopicContext = { hasDocuments: boolean; hasPrep: boolean };
type TTopicReplyMaker = (heard: string, context: TTopicContext) => TTopicReply;

const safetyTopic =
  ({ text, ...hint }: TReplyHint & { text: string }, supports: THelpCard[], agent?: TAgent): TTopicReplyMaker =>
  (heard, { hasDocuments }) => {
    const reply = cannotCall(heard)
      ? '이야기해 줘서 고마워요. 전화하지 않고 상담을 시작할 수 있는 방법을 준비했어요.'
      : text;
    return { agent, hint, supports, text: hasDocuments ? `${reply} 서류 안내는 그대로 있어요.` : reply };
  };

const CONTROL_TEXT = '말해 줘서 고마워요. 혼자 견디지 않아도 괜찮아요. 이런 일로도 상담할 수 있어요.';

const replyToControl = safetyTopic(
  { text: CONTROL_TEXT, notice: '돈을 마음대로 쓰지 못하는 일도 상담할 수 있어요.' },
  [CARD_FREE_LEGAL, CARD_EMERGENCY_LIVELIHOOD],
  'legal',
);

const QUIET_CONTROL_TEXT =
  '말하기 쉽지 않았을 텐데 이야기해 줘서 고마워요. 돈을 쓸 때마다 따진다니 많이 답답하셨겠어요. ' +
  '지금은 전화하기 어렵다고 하셔서, 소리 내지 않고 글로 상담을 시작하는 방법을 맨 위에 올려 두었어요. ' +
  '처음 보낼 문장은 고쳐도 되고 건너뛰어도 돼요.';

export const TOPIC_REPLIES: Record<TTopic, TTopicReplyMaker> = {
  threat: safetyTopic(
    {
      text:
        '많이 무섭고 불안하셨겠어요. 이야기해 줘서 고마워요. ' +
        '어떻게 하면 좋을지 같이 이야기할 수 있는 곳이 있어요. ' +
        '지금 위험하다고 느끼면 위쪽 ‘지금 위험해요’를 눌러 주세요.',
      notice: '겁을 주는 말도 상담받을 수 있는 일이에요.',
    },
    [CARD_FREE_LEGAL],
    'legal',
  ),
  control: (heard, context) => {
    const reply = replyToControl(heard, context);
    if (!cannotCall(heard) || !/따지|따져/.test(heard)) return reply;
    const documents = context.hasDocuments ? ' 서류 안내는 바로 아래에 그대로 있어요.' : '';
    return { ...reply, text: `${QUIET_CONTROL_TEXT}${documents}` };
  },
  isolation: safetyTopic(
    { text: CONTROL_TEXT, notice: '만나는 사람이나 연락을 막는 일도 상담할 수 있어요.' },
    [CARD_FREE_LEGAL],
    'legal',
  ),
  anger: safetyTopic(
    {
      text: '마음 편히 있기 어려우셨겠어요. 이야기해 줘서 고마워요.',
      notice: '자주 겁이 나거나 눈치를 보게 된다면 상담해도 괜찮아요.',
    },
    [],
  ),
  physical: safetyTopic(
    {
      text:
        '많이 놀라고 힘드셨겠어요. 이야기해 줘서 고마워요. ' +
        '지금 위험하다고 느끼면 위쪽 ‘지금 위험해요’를 눌러 주세요.',
      notice: '다친 곳이 있다면 치료 지원도 확인할 수 있어요.',
    },
    [CARD_RECOVERY_MEDICAL, CARD_FREE_LEGAL],
    'legal',
  ),
  sexual: safetyTopic(
    {
      text: '말하기 쉽지 않았을 텐데 이야기해 줘서 고마워요. 편한 만큼만 말해도 괜찮아요.',
      notice: '원하지 않는 일을 겪었다면 상담할 수 있어요.',
    },
    [CARD_SUPPORT_CONNECT],
    'legal',
  ),
  stalking: safetyTopic(
    {
      text: '그런 일이 계속되고 있다니 걱정돼요. 어떻게 하면 좋을지 같이 이야기할 수 있는 곳이 있어요.',
      notice: '원하지 않는데 계속 찾아오는 것도 상담받을 수 있는 일이에요.',
    },
    [CARD_FREE_LEGAL],
    'legal',
  ),
  documents: (heard, { hasPrep }) => ({
    agent: 'livelihood',
    text:
      (/월세.*부담/.test(heard)
        ? '월세가 부담돼서 걱정이 많으셨겠어요. 주민센터에 갈 때는 신분증, 임대차계약서 사본, 통장 사본을 먼저 챙기면 돼요. ' +
          '신청서는 주민센터에서 적으니 미리 준비하지 않아도 괜찮아요. '
        : '주민센터에 주거급여를 신청하러 갈 때 챙길 것을 한 장으로 정리했어요. ') +
      `챙긴 서류는 아래에서 눌러 표시해 보세요.${hasPrep ? ' 준비서에도 같이 넣어 두었어요.' : ''}`,
  }),
  rent: (heard) => ({
    agent: 'livelihood',
    text:
      '월세 때문에 걱정이 많으셨겠어요. 월세 부담을 덜어 주는 제도가 있어요. ' +
      '지원 대상인지는 먼저 물어보면 알 수 있어요.',
    supports: [heardCard(CARD_HOUSING_BENEFIT, heard), CARD_EMERGENCY_HOUSING, CARD_YOUTH_RENT],
  }),
  money: (heard) => ({
    agent: 'livelihood',
    text: '많이 막막하셨겠어요. 먼저 확인해 볼 곳을 찾았어요. 생활비가 부족해진 이유를 여쭤봐도 될까요?',
    hint: { quickReplies: ['일이 줄었어요', '카드를 못 쓰게 해요', '말하기 어려워요'] },
    supports: [heardCard(CARD_EMERGENCY_LIVELIHOOD, heard), CARD_LIVELIHOOD_BENEFIT, CARD_WELFARE_CENTER],
  }),
  job: (heard) => ({
    agent: 'livelihood',
    text: '갑자기 일이 줄면 정말 막막하죠. 생계비를 지원하는 제도가 있으니 같이 확인해 봐요.',
    supports: [heardCard(CARD_EMERGENCY_LIVELIHOOD, heard)],
  }),
  housing: (heard) => ({
    agent: 'livelihood',
    text: '지낼 곳이 걱정이면 다른 일도 손에 잡히지 않죠. 먼저 물어볼 수 있는 곳을 찾았어요.',
    supports: [heardCard(CARD_HOUSING_BENEFIT, heard), CARD_EMERGENCY_HOUSING],
  }),
  medical: (heard) => ({
    agent: 'livelihood',
    text: '아픈데 병원비까지 걱정이면 많이 힘드셨겠어요. 의료비를 지원하는 제도가 있으니 같이 확인해 봐요.',
    supports: [heardCard(CARD_EMERGENCY_MEDICAL, heard)],
  }),
  family: () => ({
    text: '가족과의 일이군요. 어떤 일이 있었는지 편한 만큼만 말해 주세요.',
    hint: { quickReplies: ['카드를 못 쓰게 해요', '자꾸 화를 내요', '말하기 어려워요'] },
  }),
};
