const DOT_DELAYS = ['0ms', '150ms', '300ms'];

export default function TypingIndicator() {
  return (
    <div className="flex" role="status">
      <div className="flex items-center gap-2 rounded-xl rounded-bl-sm border border-gray-200 bg-white px-4 py-3">
        <span className="flex gap-1" aria-hidden>
          {DOT_DELAYS.map((animationDelay) => (
            <span
              key={animationDelay}
              className="size-1.5 animate-bounce rounded-full bg-pea-500"
              style={{ animationDelay }}
            />
          ))}
        </span>
        <span className="text-body text-gray-900">말콩이 알맞은 도움을 찾고 있어요</span>
      </div>
    </div>
  );
}
