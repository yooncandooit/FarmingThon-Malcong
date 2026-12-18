import { block, findFrontendFile, readInput } from './utils.mjs';

const target = findFrontendFile(readInput().tool_input?.file_path);

if (target?.path === 'src/types/api.ts') {
  block(
    'src/types/api.ts는 자동으로 만드는 파일입니다. backend/app/schemas를 고친 뒤 ' +
      'backend에서 python scripts/export_schema.py를 실행하세요.',
  );
}

if (target?.path.startsWith('src/pages/')) {
  block('src/pages에 파일을 두면 Next.js가 Pages Router로 인식합니다. 화면은 src/app 아래에 만드세요.');
}
