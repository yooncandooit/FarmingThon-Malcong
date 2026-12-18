import Link from 'next/link';

export default function PortalDemoBar() {
  return (
    <div className="bg-portal-100">
      <div className="mx-auto flex max-w-portal items-center justify-between gap-4 px-4 py-1 text-caption">
        <p>시연용 가상 화면이며, 실제 기관 누리집이 아닙니다.</p>
        <Link href="/safety-net" className="font-semibold whitespace-nowrap underline max-lg:hidden">
          지자체 화면
        </Link>
      </div>
    </div>
  );
}
