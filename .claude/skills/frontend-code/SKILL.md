---
name: frontend-code
description: 말콩 frontend 코드의 폴더 구조, 이름 짓기, 컴포넌트 나누기, 상태와 서버 데이터 다루기. frontend/src에 컴포넌트, 훅, 유틸, 타입, 화면을 새로 만들거나 나누거나 옮길 때, 코드를 어디에 둘지 정할 때 사용한다.
---

# 코드 구조

Next.js 16(App Router), React 19, TypeScript, Tailwind CSS v4, Zustand, TanStack Query를 쓴다. Next.js 16은 이전 버전과 다른 점이 많다. API가 확실하지 않으면 `frontend/node_modules/next/dist/docs/`에서 확인하고 쓴다.

## 화면과 틀

| 주소 | page | 틀 |
|---|---|---|
| `/` | `app/(portal)/page.tsx` | `layouts/portalShell.tsx` |
| `/chat` | `app/(user)/chat/page.tsx` | `layouts/userShell.tsx` |
| `/safety-net` | `app/(admin)/safety-net/page.tsx` | `layouts/adminShell.tsx` |

`page.tsx`는 화면 컴포넌트를 부르기만 한다.

## 폴더

| 만드는 것 | 위치 | 이름 |
|---|---|---|
| 도메인 컴포넌트 | `components/<도메인>/` | `helpCard.tsx` |
| 여러 도메인이 쓰는 기본 요소 | `components/common/{inputs,feedback,display}/` | `button.tsx` |
| 훅 | `hooks/<도메인>/` | `useFirstSentence.ts` |
| 화면과 상관없는 계산 | `utils/<도메인>/` | 내보내는 함수 이름과 같게 |
| API 호출 | `apis/<도메인>/` | `region.ts` |
| 타입 | `types/<도메인>/` | `TPrep.ts` |
| 문구와 고정 값 | `constants/` | `chat.ts` |
| 여러 화면이 나누는 상태 | `stores/` | `sessionStore.ts` |
| 가상 데이터 | `mocks/` | `mockChat.ts` |

도메인은 `portal`(시작 화면), `chat`, `card`, `prep`(준비서), `emergency`, `safety`(안전 바), `region`(구와 동), `map`, `admin`(지자체), `demo`다. 새 도메인을 만들기 전에 이 안에 들어갈 자리가 있는지 먼저 본다.

`src/pages`는 만들지 않는다. 폴더만 있어도 Next.js가 Pages Router로 인식한다.

## 이름

- 파일은 camelCase, 컴포넌트는 PascalCase.
- type은 `T`, interface는 `I`로 시작한다(ESLint가 확인).
- boolean은 `is`, `has`, `can`, `should`로 시작한다.
- 이벤트 prop은 `onClose`, 안에서 만드는 함수는 `closeModal`처럼 하는 일을 적는다.
- 컴포넌트와 훅은 `export default function`, 유틸은 이름으로 내보낸다.

## 컴포넌트를 나누는 기준

파일 하나에 컴포넌트 하나를 둔다. 다음 중 하나라도 맞으면 파일을 나눈다.

- 목록, 폼, 안내, 범례처럼 이름을 붙일 수 있는 구역이다.
- 그 구역만 쓰는 상태가 있다.
- 다른 화면에서도 쓴다.

줄 수만 보고 나누지 않는다. 다음은 컴포넌트 밖으로 뺀다.

- 포커스, 타이머, 단축키, 저장 같은 동작: `hooks`
- 값 고르기, 문장 만들기, 좌표 계산: `utils`
- 두 곳 이상에서 쓰는 문구: `constants`

나누는 작업에서는 DOM 구조, 클래스, 문구를 바꾸지 않는다. 쓰는 곳이 없어진 컴포넌트, prop, 색은 같이 지운다.

## 상태

| 무엇 | 어디에 |
|---|---|
| 한 컴포넌트에서만 쓰는 값 | `useState` |
| 대화, 카드, 준비서, 지역 | `stores/sessionStore.ts` |
| 글씨 크기 | `stores/preferenceStore.ts` |
| 서류 체크 | `stores/checklistStore.ts`(기기에 저장하는 유일한 값) |
| AI 멈춤 시연 | `stores/demoStore.ts` |
| 서버에서 읽는 값 | TanStack Query |

- 스토어에서는 필요한 값만 고른다. `useSessionStore((state) => state.cards)`
- 이벤트 안에서 최신 값이 필요하면 `useSessionStore.getState()`를 쓴다.
- 다른 값에서 계산할 수 있는 값은 상태로 두지 않는다.
- 서버 데이터를 `useEffect`와 `useState`로 가져오지 않는다.

## 서버 데이터

- 일반 요청은 `apis/axiosInstance.ts`, `/api/chat` 스트림은 `apis/chat/chat.ts`의 `fetch`를 쓴다.
- 쿼리 키는 `constants/querykeys/queryKeys.ts`에 모은다.
- `queryFn`이 받은 `signal`을 요청에 넘겨서 화면을 떠나면 취소되게 한다.
- 이용자가 고른 지역으로 찾은 결과는 `gcTime: 0`으로 남기지 않는다(`hooks/region/usePlaces.ts`).
- 서버 타입은 `types/api.ts`에서 가져온다. 이 파일은 자동으로 만든다. `backend/app/schemas/`를 고치고 `backend`에서 `python scripts/export_schema.py`를 실행한다.

## 적는 방법

- 한 줄은 120자까지. 긴 클래스는 성격별로 나눠 `cn('배치', '색과 글자', 조건 && '상태')`로 적는다.
- import는 `@/` 별칭, 같은 폴더는 `./`. 순서는 ESLint가 맞춘다.
- 주석 대신 이름으로 뜻을 드러낸다. 숫자에는 `REPLY_TIMEOUT_MS`처럼 이름을 붙인다.
- `'use client'`는 상태, 이벤트, 브라우저 API를 쓰는 파일에만 둔다.
- 패키지를 새로 넣기 전에 팀에 묻는다.
