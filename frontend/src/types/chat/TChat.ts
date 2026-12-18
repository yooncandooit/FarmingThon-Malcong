import type { TCrisisKind } from '@/constants/emergency';
import type { CardsEvent, ChatRequest, CrisisEvent, DoneEvent, ErrorEvent, Place } from '@/types/api';
import type { TChatCard } from '@/types/card/TChatCard';
import type { THelpCard } from '@/types/card/THelpCard';
import type { TMalkongMood } from '@/types/character/TMalkong';

export type TAgent = 'livelihood' | 'legal' | 'review';

export type TChatRole = 'user' | 'assistant';

export type TChatMessage = {
  id: string;
  role: TChatRole;
  text: string;
  mood?: TMalkongMood;
  quickReplies?: string[];
  notice?: string;
  cards?: TChatCard[];
  hasPrep?: boolean;
  emergency?: TCrisisKind;
  nearbyPolice?: Place;
  canRetry?: boolean;
  joinedAgent?: TAgent;
};

export type TReplyHint = Pick<TChatMessage, 'mood' | 'quickReplies' | 'notice'>;

export type TChatRequest = ChatRequest;

export type TStreamCard = CardsEvent['cards'][number] | THelpCard;

export type TChatEvent =
  | CrisisEvent
  | { type: 'cards'; cards: TStreamCard[] }
  | (DoneEvent & { hint?: Pick<TReplyHint, 'mood'> })
  | ErrorEvent
  | { type: 'agent_joined'; agent: TAgent };
