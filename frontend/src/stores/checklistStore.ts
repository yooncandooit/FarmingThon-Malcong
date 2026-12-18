import { create } from 'zustand';
import { persist } from 'zustand/middleware';

type TChecklistState = {
  checked: Record<string, string[]>;
  toggle: (cardId: string, name: string) => void;
  clearCard: (cardId: string) => void;
};

export const useChecklistStore = create<TChecklistState>()(
  persist(
    (set) => ({
      checked: {},
      toggle: (cardId, name) =>
        set(({ checked }) => {
          const prev = checked[cardId] ?? [];
          const next = prev.includes(name) ? prev.filter((item) => item !== name) : [...prev, name];
          return { checked: { ...checked, [cardId]: next } };
        }),
      clearCard: (cardId) =>
        set(({ checked }) => ({
          checked: Object.fromEntries(Object.entries(checked).filter(([id]) => id !== cardId)),
        })),
    }),
    { name: 'checklist', partialize: ({ checked }) => ({ checked }) },
  ),
);

export const clearChecklist = () => {
  useChecklistStore.setState({ checked: {} });
  useChecklistStore.persist.clearStorage();
};
