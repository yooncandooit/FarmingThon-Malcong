import type { TPrepSheet } from '@/types/prep/TPrep';

import PrepEditField from './prepEditField';
import { CELL } from './prepStyles';

const LABEL = 'w-24 border-r border-gray-200 bg-pea-50 px-3 py-3 text-left align-top font-bold sm:w-36 sm:px-4';

type TPrepBasicsProps = { sheet: TPrepSheet; isEditing: boolean; onEdit: (patch: Partial<TPrepSheet>) => void };

export default function PrepBasics({ sheet, isEditing, onEdit }: TPrepBasicsProps) {
  return (
    <table className="w-full border-collapse">
      <tbody className="divide-y divide-gray-200">
        <tr>
          <th scope="row" className={LABEL}>
            지금 상황
          </th>
          <td className={CELL}>
            {isEditing ? (
              <PrepEditField
                label="지금 상황"
                value={sheet.situation.join('\n')}
                onChange={(value) => onEdit({ situation: value.split('\n') })}
              />
            ) : (
              <ul className="flex flex-col gap-1">
                {sheet.situation.map((line) => (
                  <li key={line}>{line}</li>
                ))}
              </ul>
            )}
          </td>
        </tr>
        <tr>
          <th scope="row" className={LABEL}>
            할 말
          </th>
          <td className={CELL}>
            {isEditing ? (
              <PrepEditField label="할 말" value={sheet.script} onChange={(script) => onEdit({ script })} />
            ) : (
              `“${sheet.script}”`
            )}
          </td>
        </tr>
      </tbody>
    </table>
  );
}
