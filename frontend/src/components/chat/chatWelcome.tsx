import QuickReplies from './quickReplies';

const FIRST_REPLIES = ['생활비가 없어요', '지낼 곳이 걱정돼요', '가족 때문에 힘들어요'];

export default function ChatWelcome({ onSelect }: { onSelect: (text: string) => void }) {
  return (
    <div className="flex flex-col items-center gap-3 pt-26 text-center short:pt-0">
      <h1 className="text-display font-bold text-gray-900">요즘 어떤 고민이 있나요?</h1>
      <p className="text-body-lg text-gray-900">
        안녕하세요, 저는 말콩이에요.
        <br />
        생활비, 집, 가족 이야기 무엇이든 괜찮아요.
      </p>
      <QuickReplies options={FIRST_REPLIES} onSelect={onSelect} className="justify-center pt-3" />
    </div>
  );
}
