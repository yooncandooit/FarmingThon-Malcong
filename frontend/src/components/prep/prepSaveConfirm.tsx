'use client';

import { useState } from 'react';

import Button from '@/components/common/inputs/button';

type TPrepSaveConfirmProps = {
  isSaving: boolean;
  onSave: () => void;
  onCopy: () => void;
  onCancel: () => void;
};

export default function PrepSaveConfirm({ isSaving, onSave, onCopy, onCancel }: TPrepSaveConfirmProps) {
  const [isShared, setIsShared] = useState(false);

  return (
    <div
      role="group"
      aria-label={isShared ? '저장 안내' : '저장하기 전에 확인'}
      className="flex flex-col gap-3 rounded-lg bg-notice-50 p-4 text-body-lg text-gray-900"
    >
      {isShared ? (
        <p>
          저장하면 사진첩이나 내려받은 파일에서 다른 사람이 볼 수 있어요. 저장하지 말고 글로 복사해서, 나만 보는 곳에
          붙여 넣는 방법을 추천해요.
        </p>
      ) : (
        <p className="font-bold">이 기기를 다른 사람도 보나요?</p>
      )}
      <div className="grid grid-cols-2 gap-2">
        {isShared ? (
          <>
            <Button fullWidth className="col-span-2 px-2" disabled={isSaving} onClick={onCopy}>
              글로 복사하기
            </Button>
            <Button variant="outline" fullWidth className="px-2" disabled={isSaving} onClick={onCancel}>
              저장하지 않기
            </Button>
            <Button variant="outline" fullWidth className="px-2" disabled={isSaving} onClick={onSave}>
              {isSaving ? '저장하는 중' : '그래도 저장'}
            </Button>
          </>
        ) : (
          <>
            <Button fullWidth className="px-2" disabled={isSaving} onClick={onSave}>
              {isSaving ? '저장하는 중' : '나만 봐요'}
            </Button>
            <Button variant="outline" fullWidth className="px-2" disabled={isSaving} onClick={() => setIsShared(true)}>
              다른 사람도 봐요
            </Button>
          </>
        )}
      </div>
    </div>
  );
}
