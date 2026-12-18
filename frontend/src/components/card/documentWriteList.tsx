import ExternalLink from '@/components/common/display/externalLink';
import type { TDocumentCard } from '@/types/card/TChatCard';

export default function DocumentWriteList({ docs }: { docs: TDocumentCard['writeDocs'] }) {
  return (
    <ul className="divide-y divide-gray-200">
      {docs.map((doc) => (
        <li key={doc.name} className="px-3 py-2.5 sm:px-4">
          <span className="font-semibold">{doc.name}</span>
          {doc.note && <span className="block">{doc.note}</span>}
          {doc.issueUrl && <ExternalLink href={doc.issueUrl}>서식 안내 보기</ExternalLink>}
        </li>
      ))}
    </ul>
  );
}
