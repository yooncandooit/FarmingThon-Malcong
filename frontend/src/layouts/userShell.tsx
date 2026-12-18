'use client';

import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

import ConfirmModal from '@/components/common/feedback/confirmModal';
import EmergencyModal from '@/components/emergency/emergencyModal';
import SafetyBar from '@/components/safety/safetyBar';
import { useSessionStore } from '@/stores/sessionStore';

export default function UserShell({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const [visit, setVisit] = useState(0);
  const [modal, setModal] = useState<'leave' | 'emergency' | null>(null);
  const isStarted = useSessionStore((state) => state.messages.length > 0);
  const hasPrep = useSessionStore((state) => state.prep !== null);

  const closeModal = () => setModal(null);

  useEffect(
    () => () => {
      useSessionStore.getState().reset();
      setModal(null);
      setVisit((prev) => prev + 1);
    },
    [],
  );

  return (
    <div className="relative mx-auto flex h-dvh w-full max-w-3xl flex-col">
      <SafetyBar onAskLeave={isStarted ? () => setModal('leave') : undefined} onDanger={() => setModal('emergency')} />
      <main key={visit} inert={modal !== null} className="flex min-h-0 flex-1 flex-col">
        {children}
      </main>
      {modal === 'emergency' && <EmergencyModal onClose={closeModal} />}
      {modal === 'leave' && (
        <ConfirmModal
          title="상담을 나갈까요?"
          description={
            hasPrep
              ? '나가면 대화와 카드가 모두 사라져요. 준비서가 필요하면 먼저 이미지로 저장해 주세요.'
              : '나가면 대화와 카드가 모두 사라져요.'
          }
          confirmLabel="나가기"
          cancelLabel="계속 이야기하기"
          onConfirm={() => router.replace('/')}
          onCancel={closeModal}
        />
      )}
    </div>
  );
}
