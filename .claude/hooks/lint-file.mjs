import { existsSync, readFileSync } from 'node:fs';

import { block, findFrontendFile, readInput, runTool } from './utils.mjs';

const target = findFrontendFile(readInput().tool_input?.file_path);
if (!target || !existsSync(target.file)) process.exit(0);

const { file, root, path } = target;

const check = () => {
  if (/^src\/.+\.tsx?$/.test(path)) {
    return runTool(root, 'eslint/bin/eslint.js', ['--fix', '--max-warnings', '0', '--no-warn-ignored', file]);
  }
  if (/^src\/.+\.(css|json)$/.test(path)) {
    return runTool(root, 'prettier/bin/prettier.cjs', ['--write', file]);
  }
  if (path === 'next.config.ts' && !readFileSync(file, 'utf8').includes('compress: false')) {
    return { ok: false, output: 'compress: false를 지우면 카드가 답이 끝날 때까지 나오지 않습니다. 다시 넣으세요.' };
  }
  return { ok: true, output: '' };
};

const { ok, output } = check();
if (!ok) block(`frontend/${path}에서 고칠 것이 있습니다.\n${output}`);
