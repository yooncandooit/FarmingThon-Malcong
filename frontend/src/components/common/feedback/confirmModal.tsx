'use client';

import Button from '@/components/common/inputs/button';

import Modal from './modal';

type TConfirmModalProps = {
  title: string;
  description: string;
  confirmLabel: string;
  cancelLabel: string;
  onConfirm: () => void;
  onCancel: () => void;
};

export default function ConfirmModal({
  title,
  description,
  confirmLabel,
  cancelLabel,
  onConfirm,
  onCancel,
}: TConfirmModalProps) {
  return (
    <Modal label={title} onClose={onCancel} className="text-center">
      <h2 className="text-title-lg font-bold">{title}</h2>
      <p className="mt-2 text-body-lg">{description}</p>
      <div className="mt-5 flex flex-wrap-reverse gap-2">
        <Button variant="outline" className="flex-1 px-3 whitespace-nowrap" onClick={onConfirm}>
          {confirmLabel}
        </Button>
        <Button className="flex-1 px-3 whitespace-nowrap" onClick={onCancel}>
          {cancelLabel}
        </Button>
      </div>
    </Modal>
  );
}
