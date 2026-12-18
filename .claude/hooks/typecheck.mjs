import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { join } from 'node:path';

import { block, readInput, runTool } from './utils.mjs';

const { cwd = process.cwd(), stop_hook_active: isRetry } = readInput();
const git = (...args) => spawnSync('git', ['-C', cwd, ...args], { encoding: 'utf8' }).stdout?.trim() ?? '';

const root = join(git('rev-parse', '--show-toplevel'), 'frontend');
if (isRetry || !existsSync(join(root, 'next-env.d.ts'))) process.exit(0);

const changed = git('status', '--porcelain', '--untracked-files=all', '--', join(root, 'src'));
if (!/\.tsx?"?$/m.test(changed)) process.exit(0);

const errors = runTool(root, 'typescript/bin/tsc', ['--noEmit', '--pretty', 'false'])
  .output.split('\n')
  .filter((line) => line.startsWith('src/'));
if (errors.length > 0) block(`타입 오류가 ${errors.length}개 있습니다.\n${errors.slice(0, 20).join('\n')}`);
