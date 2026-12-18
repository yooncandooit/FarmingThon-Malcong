import type { Metadata } from 'next';

import { getSafetyNet } from '@/apis/region/region';
import SafetyNetBoard from '@/components/admin/safetyNetBoard';

export const metadata: Metadata = { title: '지역 안전망 현황' };

export default async function SafetyNetPage() {
  return <SafetyNetBoard {...await getSafetyNet()} />;
}
