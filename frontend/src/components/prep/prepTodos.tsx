import type { TPrepSheet } from '@/types/prep/TPrep';
import { cn } from '@/utils/cn';

import PrepCheckBox from './prepCheckBox';
import PrepEditField from './prepEditField';
import { CELL, CHECK_CELL, SECTION_TITLE, TABLE } from './prepStyles';

type TPrepTodosProps = {
  sheet: TPrepSheet;
  checked: string[];
  isEditing: boolean;
  onEdit: (patch: Partial<TPrepSheet>) => void;
  onToggle?: (name: string) => void;
};

export default function PrepTodos({ sheet, checked, isEditing, onEdit, onToggle }: TPrepTodosProps) {
  return (
    <table className={TABLE}>
      <caption className={cn(SECTION_TITLE, 'border-b border-gray-200')}>챙길 것</caption>
      <tbody className="divide-y divide-gray-200">
        {isEditing ? (
          <tr>
            <td className={CELL}>
              <PrepEditField
                label="챙길 것"
                value={sheet.todos.join('\n')}
                onChange={(value) => onEdit({ todos: value.split('\n') })}
              />
            </td>
          </tr>
        ) : (
          sheet.todos.map((todo) => (
            <tr key={todo}>
              <td className={CELL}>{todo}</td>
              <td className={CHECK_CELL}>
                <PrepCheckBox
                  label={`${todo} 챙김`}
                  isChecked={checked.includes(todo)}
                  onToggle={onToggle && (() => onToggle(todo))}
                />
              </td>
            </tr>
          ))
        )}
      </tbody>
    </table>
  );
}
