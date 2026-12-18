import MalkongInvite from './malkongInvite';

export default function PortalFloating() {
  return (
    <aside aria-label="바로가기" className="pointer-events-none fixed right-3 bottom-3 z-30 sm:right-7 sm:bottom-7">
      <MalkongInvite />
    </aside>
  );
}
