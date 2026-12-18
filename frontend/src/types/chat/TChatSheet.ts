import type { TChatCard } from '@/types/card/TChatCard';

export type TChatSheet = { kind: 'collection' } | { kind: 'card'; card: TChatCard } | { kind: 'prep' };
