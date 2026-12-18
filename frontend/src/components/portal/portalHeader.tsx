'use client';

import useQuickExitShortcut from '@/hooks/safety/useQuickExitShortcut';

import PortalDemoBar from './portalDemoBar';
import PortalMainMenu from './portalMainMenu';

export default function PortalHeader() {
  useQuickExitShortcut();

  return (
    <header className="sticky top-0 z-40 flex flex-col border-b border-portal-200 bg-white">
      <PortalDemoBar />
      <div className="mx-auto w-full max-w-portal px-4">
        <PortalMainMenu />
      </div>
    </header>
  );
}
