import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export const readInput = () => JSON.parse(readFileSync(0, 'utf8') || '{}');

export const findFrontendFile = (filePath = '') => {
  const file = filePath.replaceAll('\\', '/');
  const [, root, path] = file.match(/^(.*\/frontend)\/(.+)$/) ?? [];
  return root && existsSync(join(root, 'next.config.ts')) ? { file, root, path } : null;
};

export const runTool = (root, script, args) => {
  const bin = join(root, 'node_modules', script);
  if (!existsSync(bin)) return { ok: true, output: '' };
  const { status, stdout, stderr } = spawnSync(process.execPath, [bin, ...args], { cwd: root, encoding: 'utf8' });
  return { ok: status === 0, output: `${stdout}${stderr}`.trim() };
};

export const block = (message) => {
  console.error(message);
  process.exit(2);
};
