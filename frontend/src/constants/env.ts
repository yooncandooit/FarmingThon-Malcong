export const ENV = {
  KAKAO_JS_KEY: process.env.NEXT_PUBLIC_KAKAO_JS_KEY ?? '',
  DEMO_MODE: process.env.NEXT_PUBLIC_DEMO !== '0',
  USE_MOCK: process.env.NEXT_PUBLIC_USE_MOCK !== '0',
} as const;
