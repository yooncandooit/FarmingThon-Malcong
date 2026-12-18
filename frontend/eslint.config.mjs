import { defineConfig, globalIgnores } from 'eslint/config';
import nextVitals from 'eslint-config-next/core-web-vitals';
import nextTs from 'eslint-config-next/typescript';
import prettierRecommended from 'eslint-plugin-prettier/recommended';
import simpleImportSort from 'eslint-plugin-simple-import-sort';

const DEFAULT_COLORS = [
  ...['slate', 'zinc', 'neutral', 'stone', 'red', 'orange', 'amber', 'yellow', 'lime', 'green', 'emerald', 'teal'],
  ...['cyan', 'sky', 'blue', 'indigo', 'violet', 'purple', 'fuchsia', 'pink', 'rose'],
].join('|');

const inText = (pattern, message) =>
  [`Literal[value=/${pattern}/]`, `TemplateElement[value.raw=/${pattern}/]`, `JSXText[value=/${pattern}/]`].map(
    (selector) => ({ selector, message }),
  );

const GRAY_TEXT = 'text-gray-(25|50|100|200|300|500|800)\\b';
const GRAY_TEXT_MESSAGE = '글자는 text-gray-900만 씁니다. 보조 글자는 크기와 굵기로 구분하세요.';
const STORAGE_MESSAGE = '대화와 설정은 메모리에만 둡니다. 저장은 서류 체크(checklistStore.ts)에서만 합니다.';

const SCREEN_RULES = [
  ...inText(
    `\\b(bg|text|border|ring|outline|fill|stroke|from|via|to)-(${DEFAULT_COLORS})-[0-9]+`,
    'Tailwind 기본 색은 꺼져 있습니다. src/styles/tokens.css의 색을 쓰세요.',
  ),
  ...inText('·', '화면 문구에 가운데 점을 쓰지 않습니다. 쉼표로 나열하세요.'),
  {
    selector: `JSXOpeningElement:not(:has(JSXAttribute[name.name='aria-hidden'])) > JSXAttribute > Literal[value=/${GRAY_TEXT}/]`,
    message: GRAY_TEXT_MESSAGE,
  },
  { selector: `:not(JSXAttribute) > Literal[value=/${GRAY_TEXT}/]`, message: GRAY_TEXT_MESSAGE },
  {
    selector:
      "JSXOpeningElement:not(:has(JSXAttribute[name.name='onClick'])) > JSXAttribute[name.name='href'] :matches(Literal[value=/^(tel|sms):/], TemplateElement[value.raw=/^(tel|sms):/])",
    message: '전화와 문자 링크에는 onClick으로 guardDemoCall을 붙여야 시연에서 실제로 연결되지 않습니다.',
  },
  {
    selector: "JSXAttribute[name.name='autoPlay']",
    message: '소리와 영상을 자동으로 재생하지 않습니다.',
  },
];

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  {
    files: ['**/*.{ts,tsx}'],
    plugins: { 'simple-import-sort': simpleImportSort },
    rules: {
      'no-console': ['warn', { allow: ['warn', 'error'] }],
      'no-debugger': 'warn',
      'eqeqeq': ['error', 'always'],
      'no-var': 'error',
      'prefer-const': 'warn',

      '@typescript-eslint/no-unused-vars': ['warn', { argsIgnorePattern: '^_' }],
      '@typescript-eslint/no-explicit-any': 'warn',
      '@typescript-eslint/consistent-type-imports': 'warn',
      'no-shadow': 'off',
      '@typescript-eslint/no-shadow': 'error',

      'simple-import-sort/imports': 'warn',
      'simple-import-sort/exports': 'warn',
      'import/first': 'error',
      'import/newline-after-import': 'error',
      'import/no-duplicates': 'error',

      '@typescript-eslint/naming-convention': [
        'error',
        { selector: 'interface', format: ['PascalCase'], custom: { regex: '^I[A-Z]', match: true } },
        { selector: 'typeAlias', format: ['PascalCase'], custom: { regex: '^T[A-Z]', match: true } },
      ],

      'react/jsx-pascal-case': 'error',
      'react/self-closing-comp': 'warn',
      'react/jsx-key': 'warn',
      'react/no-array-index-key': 'warn',
    },
  },
  {
    files: ['src/**/*.{ts,tsx}'],
    rules: {
      'no-restricted-syntax': ['error', ...SCREEN_RULES],
      'no-restricted-globals': [
        'error',
        ...['localStorage', 'sessionStorage', 'indexedDB'].map((name) => ({ name, message: STORAGE_MESSAGE })),
      ],
      'no-restricted-properties': [
        'error',
        { object: 'window', property: 'localStorage', message: STORAGE_MESSAGE },
        { object: 'window', property: 'sessionStorage', message: STORAGE_MESSAGE },
        { object: 'document', property: 'cookie', message: STORAGE_MESSAGE },
      ],
    },
  },
  {
    files: ['src/**/*.{ts,tsx}'],
    ignores: ['src/stores/checklistStore.ts'],
    rules: {
      'no-restricted-imports': [
        'error',
        { paths: [{ name: 'zustand/middleware', importNames: ['persist'], message: STORAGE_MESSAGE }] },
      ],
    },
  },
  {
    files: ['src/types/speech.d.ts'],
    rules: { '@typescript-eslint/naming-convention': 'off' },
  },
  {
    files: ['src/hooks/speech/useSpeechInput.ts'],
    rules: { 'react-hooks/set-state-in-effect': 'off' },
  },
  prettierRecommended,
  {
    rules: { 'prettier/prettier': ['warn', { endOfLine: 'auto' }] },
  },
  globalIgnores(['.next/**', 'out/**', 'build/**', 'next-env.d.ts', 'src/types/api.ts']),
]);

export default eslintConfig;
