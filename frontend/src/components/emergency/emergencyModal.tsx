'use client';

import Modal from '@/components/common/feedback/modal';

import EmergencyPanel from './emergencyPanel';
import SafeNowButton from './safeNowButton';

export default function EmergencyModal({ onClose }: { onClose: () => void }) {
  return (
    <Modal label="긴급 안내" onClose={onClose} className="max-w-md p-0">
      <EmergencyPanel>
        <SafeNowButton onClick={onClose} />
      </EmergencyPanel>
    </Modal>
  );
}
