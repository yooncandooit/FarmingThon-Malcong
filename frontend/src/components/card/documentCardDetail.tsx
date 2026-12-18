'use client';

import ExternalLink from '@/components/common/display/externalLink';
import Button from '@/components/common/inputs/button';
import CommunityCenter from '@/components/region/communityCenter';
import AiNotice from '@/components/safety/aiNotice';
import useDocumentChecklist from '@/hooks/card/useDocumentChecklist';
import type { TDocumentCard } from '@/types/card/TChatCard';

import DocumentChart from './documentChart';
import DocumentChartRow from './documentChartRow';
import DocumentChartSection from './documentChartSection';
import DocumentCheckList from './documentCheckList';
import DocumentWriteList from './documentWriteList';
import SourceTag from './sourceTag';

export default function DocumentCardDetail({ card }: { card: TDocumentCard }) {
  const { required, onRequest, readyCount, hasChecked, isChecked, toggle, clear } = useDocumentChecklist(card);

  return (
    <div className="flex flex-col gap-3 text-gray-900">
      <p className="rounded-md bg-notice-50 px-3.5 py-2.5 text-body">{card.notice}</p>

      <DocumentChart
        title={`${card.serviceName} 신청 서류`}
        progress={`${required.length}개 중 ${readyCount}개 챙겼어요`}
      >
        <DocumentChartSection title="가져갈 서류">
          <DocumentCheckList docs={required} isChecked={isChecked} onToggle={toggle} />
        </DocumentChartSection>

        {onRequest.length > 0 && (
          <DocumentChartSection
            title="요청받을 수 있는 서류"
            description="모두에게 필요한 건 아니에요. 주민센터에 물어본 뒤 준비해도 돼요."
          >
            <DocumentCheckList docs={onRequest} isChecked={isChecked} onToggle={toggle} />
          </DocumentChartSection>
        )}

        {card.writeDocs.length > 0 && (
          <DocumentChartSection
            title="주민센터에서 적는 서류"
            description="양식은 주민센터에 있어요. 미리 준비하지 않아도 돼요."
          >
            <DocumentWriteList docs={card.writeDocs} />
          </DocumentChartSection>
        )}

        <DocumentChartSection title="신청하는 곳">
          <dl className="[&>*:first-child]:border-t-0">
            <DocumentChartRow label="신청 방법">
              <p>{card.applyRoute}</p>
              {card.applyUrl && <ExternalLink href={card.applyUrl}>공식 안내 열기</ExternalLink>}
            </DocumentChartRow>
          </dl>
          <CommunityCenter />
        </DocumentChartSection>
      </DocumentChart>

      <div className="flex flex-wrap items-center justify-between gap-2 rounded-md bg-pea-50 px-3.5 py-2.5 text-body">
        <p>체크한 내용만 이 기기에 남아요. 대화는 남지 않아요.</p>
        <Button size="sm" variant="outline" disabled={!hasChecked} onClick={clear}>
          체크 지우기
        </Button>
      </div>
      <SourceTag source={card.source} verifyAt={card.verifyAt} />
      <AiNotice />
    </div>
  );
}
