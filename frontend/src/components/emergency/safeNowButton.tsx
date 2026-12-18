import { CircleCheck } from 'lucide-react';

import Button from '@/components/common/inputs/button';
import { SAFE_NOW } from '@/constants/chat';

export default function SafeNowButton({ onClick }: { onClick: () => void }) {
  return (
    <Button onClick={onClick}>
      <CircleCheck size={20} aria-hidden className="text-pea-700" />
      {SAFE_NOW}
    </Button>
  );
}
