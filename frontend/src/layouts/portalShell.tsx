import PortalFloating from '@/components/portal/portalFloating';
import PortalFooter from '@/components/portal/portalFooter';
import PortalHeader from '@/components/portal/portalHeader';

export default function PortalShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col bg-white">
      <PortalHeader />
      <main className="mx-auto w-full max-w-portal flex-1 px-4 pt-16 pb-14 max-sm:pt-6">{children}</main>
      <PortalFooter />
      <PortalFloating />
    </div>
  );
}
