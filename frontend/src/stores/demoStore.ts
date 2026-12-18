import { create } from 'zustand';

type TDemoState = { isAiOff: boolean; toggleAi: () => void };

export const useDemoStore = create<TDemoState>()((set) => ({
  isAiOff: false,
  toggleAi: () => set((state) => ({ isAiOff: !state.isAiOff })),
}));
