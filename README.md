# Malcong · 말콩

AI 기반 맞춤형 상담 및 사회적 안전망 연계 서비스 (Farmsystem 파밍톤 20조 복지니)

생활 고민을 이야기하면 확인해 볼 지원과 가까운 상담소를 안내하고, 첫 상담에 가져갈 준비서를 만들어 줘요.

## 구조

```
Malcong/
├── frontend/   Next.js · TypeScript · Tailwind CSS  (당사자 화면 · 지자체 현황판 · 상담사 프로토타입)
└── backend/    Python · FastAPI · LangGraph         (위기 감지 · 에이전트 · 검색 · 공공데이터)
```

언어가 달라서 패키지 관리는 폴더마다 따로 해요. 프론트는 `frontend/`에서 pnpm, 백엔드는 `backend/`에서 Python 가상환경.

## 커밋 규칙

`[타입] 설명` 형식으로 쓰고, Git 훅(`.githooks/`)이 맞지 않는 커밋을 막아요. 화면 코드를 고쳤으면 ESLint와 타입도 함께 검사해요. 저장소를 받은 뒤 한 번만 켜면 돼요. `frontend/`에서 `pnpm install`을 하면 자동으로 켜져요.

```bash
git config core.hooksPath .githooks
```

- 타입: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `data`(공공데이터 추가와 정제)
- 설명은 한국어로, 첫 줄은 72자 미만으로 써요.
- AI 출처(`Co-Authored-By` 줄, "Generated with Claude Code" 등)는 남기지 않아요.

## 실행

```bash
cd frontend
pnpm install                 # 환경변수는 기본값으로 동작해요. 바꾸려면 .env.example 참고
pnpm dev                     # http://localhost:3000
```

- 시작 화면(가상 주거급여 페이지): http://localhost:3000, 말콩 상담: http://localhost:3000/chat
- 프론트의 `/api/*` 요청은 `BACKEND_URL`(기본 `http://localhost:8000`)로 넘어가요.
