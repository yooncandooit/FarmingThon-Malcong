import ExternalLink from '@/components/common/display/externalLink';
import Checkbox from '@/components/common/inputs/checkbox';
import { DOCUMENT_GUIDES } from '@/constants/documentGuide';
import type { TDocumentCard } from '@/types/card/TChatCard';

import DocumentChartRow from './documentChartRow';

type TDocumentCheckItemProps = {
  doc: TDocumentCard['bringDocs'][number];
  isChecked: boolean;
  onToggle: () => void;
};

export default function DocumentCheckItem({ doc, isChecked, onToggle }: TDocumentCheckItemProps) {
  const guide = DOCUMENT_GUIDES[doc.name];
  const links = doc.issueUrl ? [{ label: '발급하러 가기', url: doc.issueUrl }] : guide?.links;

  return (
    <li>
      <div className="px-3 py-1 sm:px-4">
        <Checkbox label={doc.name} isChecked={isChecked} onToggle={onToggle} />
      </div>
      <dl>
        {doc.note && <DocumentChartRow label="필요할 때">{doc.note}</DocumentChartRow>}
        {guide && (
          <>
            <DocumentChartRow label="준비하는 곳">
              <span className="font-semibold">{guide.where}</span>
            </DocumentChartRow>
            <DocumentChartRow label="방법">
              {guide.steps.map((step) => (
                <p key={step}>{step}</p>
              ))}
            </DocumentChartRow>
          </>
        )}
        {links && (
          <DocumentChartRow label="바로가기">
            <div className="flex flex-wrap gap-2">
              {links.map((link) => (
                <ExternalLink key={link.url} href={link.url}>
                  {link.label}
                </ExternalLink>
              ))}
            </div>
          </DocumentChartRow>
        )}
      </dl>
    </li>
  );
}
