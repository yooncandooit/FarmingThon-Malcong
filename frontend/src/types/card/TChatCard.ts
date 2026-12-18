import type { DocumentCard, SafetyCard } from '@/types/api';

import type { THelpCard } from './THelpCard';

export type TDocumentCard = DocumentCard;
export type TSafetyCard = SafetyCard;

export type TChatCard = THelpCard | TDocumentCard | TSafetyCard;
