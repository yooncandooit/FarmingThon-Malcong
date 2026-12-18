import './globals.css';

import type { Metadata, Viewport } from 'next';
import localFont from 'next/font/local';

import Providers from './providers';

const pretendard = localFont({
  src: '../assets/fonts/PretendardVariable.woff2',
  variable: '--font-pretendard',
  weight: '45 920',
  display: 'swap',
});

export const metadata: Metadata = {
  title: { default: '고민 상담', template: '%s - 고민 상담' },
  description: '생활 고민을 이야기하면 확인해 볼 지원과 가까운 상담 기관을 안내해요.',
  robots: { index: false, follow: false },
};

export const viewport: Viewport = {
  themeColor: '#fafbf7',
  interactiveWidget: 'resizes-content',
};

export default function RootLayout({ children }: LayoutProps<'/'>) {
  return (
    <html lang="ko" data-text-size="base" className={`${pretendard.variable} h-full`}>
      <body className="flex min-h-full flex-col">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
