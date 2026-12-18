import { block, readInput } from './utils.mjs';

const command = readInput().tool_input?.command ?? '';

if (/\bgit\b[^\n;&|]*\b(commit|push|merge|rebase)\b[^\n;&|]*\s--no-verify\b/.test(command)) {
  block('--no-verify로 Git 훅을 건너뛰지 않습니다. 훅이 알려 준 문제를 고친 뒤 다시 실행하세요.');
}

if (/\bgit\b[^\n;&|]*\bcommit\b[^\n;&|"']*\s-[a-mo-z]*n[a-z]*\b/.test(command)) {
  block('git commit -n은 Git 훅을 건너뜁니다. -n을 빼고 다시 실행하세요.');
}

const AI_SOURCE =
  /co-authored-by:|generated (with|by)[^a-z]*(claude|chatgpt|gpt|codex|copilot|gemini)|claude\.com\/claude-code|🤖/i;

if (/\bgh (pr|issue) (create|edit|comment|review|merge)\b/.test(command) && AI_SOURCE.test(command)) {
  block('PR과 이슈에 AI 출처를 남기지 않습니다. 해당 문구를 지우고 다시 실행하세요.');
}
