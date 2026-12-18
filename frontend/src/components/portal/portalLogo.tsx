import { House } from 'lucide-react';

export default function PortalLogo() {
  return (
    <p className="inline-flex shrink-0 items-center gap-2 text-title-lg font-extrabold whitespace-nowrap text-portal-600">
      <House size="1.25em" strokeWidth={2.5} aria-hidden />
      가상의 복지로
    </p>
  );
}
