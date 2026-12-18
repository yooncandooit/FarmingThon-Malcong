import { create } from 'zustand';

export type TTextSize = 'base' | 'lg';

type TPreferenceState = {
  textSize: TTextSize;
  setTextSize: (textSize: TTextSize) => void;
};

export const usePreferenceStore = create<TPreferenceState>()((set) => ({
  textSize: 'base',
  setTextSize: (textSize) => set({ textSize }),
}));
