import { create } from 'zustand';

import type { TCrisisKind } from '@/constants/emergency';
import type { ConvState } from '@/types/api';
import type { TChatCard } from '@/types/card/TChatCard';
import type { TAgent, TChatMessage } from '@/types/chat/TChat';
import type { TPrepSheet } from '@/types/prep/TPrep';
import type { TRegion } from '@/types/region/TRegion';

const EMPTY_CONV_STATE: ConvState = {
  concernRaised: false,
  noCall: false,
  docServiceId: null,
  prepItems: { situationSummary: '', questions: [] },
  summary: '',
};

type TSessionState = {
  entryServiceId: string | null;
  messages: TChatMessage[];
  convState: ConvState | null;
  cards: TChatCard[];
  prep: TPrepSheet | null;
  prepSummary: string | null;
  isPrepEdited: boolean;
  editedSentence: string | null;
  isSentenceSkipped: boolean;
  isSafetyFolded: boolean;
  region: TRegion | null;
  agents: TAgent[];
  crisisKind: TCrisisKind | null;
  addMessage: (message: Omit<TChatMessage, 'id'>) => string;
  updateMessage: (id: string, patch: Partial<TChatMessage>) => void;
  receiveCards: (latest: TChatCard[], kept?: TChatCard[]) => void;
  setEntryService: (entryServiceId: string) => void;
  setConvState: (convState: ConvState) => void;
  receivePrep: (prep: TPrepSheet, summary: string) => void;
  updatePrep: (prep: TPrepSheet) => void;
  editSentence: (sentence: string) => void;
  skipSentence: (isSentenceSkipped: boolean) => void;
  foldSafety: (isSafetyFolded: boolean) => void;
  setRegion: (region: TRegion) => void;
  joinAgent: (agent: TAgent) => void;
  enterCrisis: (kind: TCrisisKind) => void;
  leaveCrisis: () => void;
  reset: () => void;
};

const initialState = {
  messages: [],
  convState: null,
  cards: [],
  prep: null,
  prepSummary: null,
  isPrepEdited: false,
  editedSentence: null,
  isSentenceSkipped: false,
  isSafetyFolded: false,
  region: null,
  agents: [],
  crisisKind: null,
};

let messageSeq = 0;

const collectCards = (prev: TChatCard[], latest: TChatCard[]) => {
  const latestIds = new Set(latest.map((card) => card.id));
  return [...latest, ...prev.filter((card) => !latestIds.has(card.id))];
};

export const useSessionStore = create<TSessionState>()((set) => ({
  ...initialState,
  entryServiceId: null,
  addMessage: (message) => {
    const id = `message-${++messageSeq}`;
    set((state) => ({ messages: [...state.messages, { ...message, id }] }));
    return id;
  },
  updateMessage: (id, patch) =>
    set((state) => ({ messages: state.messages.map((item) => (item.id === id ? { ...item, ...patch } : item)) })),
  receiveCards: (latest, kept) => set((state) => ({ cards: collectCards(kept ?? state.cards, latest) })),
  setEntryService: (entryServiceId) => set({ entryServiceId }),
  setConvState: (convState) => set({ convState }),
  receivePrep: (prep, prepSummary) =>
    set((state) => {
      if (!state.prep || !state.isPrepEdited) return { prep, prepSummary };
      const names = new Set(state.prep.supports.map((support) => support.name));
      const added = prep.supports.filter((support) => !names.has(support.name));
      return { prepSummary, prep: { ...state.prep, supports: [...state.prep.supports, ...added] } };
    }),
  updatePrep: (prep) => set({ prep, isPrepEdited: true }),
  editSentence: (editedSentence) => set({ editedSentence }),
  skipSentence: (isSentenceSkipped) => set({ isSentenceSkipped }),
  foldSafety: (isSafetyFolded) => set({ isSafetyFolded }),
  setRegion: (region) => set({ region }),
  joinAgent: (agent) => set((state) => (state.agents.includes(agent) ? state : { agents: [...state.agents, agent] })),
  enterCrisis: (crisisKind) => set({ crisisKind }),
  leaveCrisis: () =>
    set((state) => ({ crisisKind: state.messages.some((item) => item.emergency === 'selfharm') ? 'selfharm' : null })),
  reset: () => set(initialState),
}));

export const getConvState = (): ConvState => {
  const { convState, entryServiceId } = useSessionStore.getState();
  return convState ?? { ...EMPTY_CONV_STATE, docServiceId: entryServiceId };
};
