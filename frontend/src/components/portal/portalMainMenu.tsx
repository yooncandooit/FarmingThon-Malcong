import { notifyNotConnected } from '@/utils/portal/notifyNotConnected';

import PortalLogo from './portalLogo';
import PortalTextSize from './portalTextSize';

const MENUS = ['복지서비스', '서비스 신청', '복지지도'];

export default function PortalMainMenu() {
  return (
    <div className="flex min-h-16 flex-wrap items-center gap-x-10 gap-y-1 py-2">
      <PortalLogo />
      <nav aria-label="주 메뉴" className="flex gap-8 max-lg:hidden">
        {MENUS.map((menu) => (
          <button
            key={menu}
            type="button"
            onClick={notifyNotConnected}
            className="text-title font-bold whitespace-nowrap hover:text-portal-600"
          >
            {menu}
          </button>
        ))}
      </nav>
      <PortalTextSize className="ml-auto" />
    </div>
  );
}
