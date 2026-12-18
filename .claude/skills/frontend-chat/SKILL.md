---
name: frontend-chat
description: 말콩 /chat 화면의 대화 흐름, 스트림 이벤트, 카드, 준비서, 지역 고르기, 가상 응답과 실제 서버 연결. frontend의 채팅, 카드, 준비서, mocks, 스트림 처리를 고치거나 백엔드와 연결할 때 사용한다.
---

# 채팅 화면

상담 화면은 `/chat` 하나다. 카드, 긴급 안내, 준비서가 모두 말콩의 답으로 온다. 안전과 관련된 부분은 `frontend-safety`를 함께 본다.

## 한 번 묻고 답을 받는 흐름

`hooks/chat/useChat.ts`의 `send`가 시작점이다.

1. 이용자 말을 대화에 넣는다.
2. `detectCrisis`로 위기를 본다. 위기면 받고 있던 답을 멈추고 긴급 안내를 띄운 뒤 끝낸다.
3. `answerLocally`로 서버 없이 답할 수 있는지 본다. 준비서 만들기, 조금 더 이야기하기, 지금은 안전하다는 답이 여기서 끝난다.
4. 남은 것만 `makeChatRequest`로 요청을 만들어 스트림을 연다.
5. 받은 이벤트는 `makeChatTurn`이 하나씩 처리한다.
6. 새 카드가 왔으면 0.9초 뒤 준비서를 만들지 묻는다.

30초(`REPLY_TIMEOUT_MS`) 안에 끝나지 않으면 실패로 보고 다시 시도 버튼을 보여 준다. 먼저 받은 카드는 지우지 않는다.

## 스트림 이벤트

| 순서 | 이벤트 | 화면에서 하는 일 |
|---|---|---|
| 1 | `crisis` | `urgent`면 긴급 안내를 띄운다 |
| 2 | `agent_joined` | 도우미가 왔다는 줄을 넣는다. 가상 응답에만 있다 |
| 3 | `cards` | 먼저 찾은 카드를 보여 준다. 첫 문장은 비어 있을 수 있다 |
| 4 | `cards` | 첫 문장까지 채운 카드로 바꾼다 |
| 5 | `done` | 답, 빠른 답, 대화 상태를 넣는다 |
| 실패 | `error` | 받은 카드는 두고 다시 시도하게 한다 |

- `done` 없이 스트림이 끝나면 실패다.
- 카드가 답보다 먼저 보여야 한다. `next.config.ts`의 `compress: false`를 지우면 카드가 답과 함께 늦게 나온다.
- 대화 상태(`convState`)는 서버가 준 그대로 다음 요청에 돌려보낸다. 화면에서 새 필드를 만들지 않는다.
- 첫 문장을 못 받으면 `FIRST_SENTENCE_FALLBACK`을 쓴다.

## 고칠 곳 찾기

| 바꿀 것 | 파일 |
|---|---|
| 화면 조립과 창 열기 | `components/chat/chatRoom.tsx`, `hooks/chat/useChatSheets.ts` |
| 대화 목록, 말풍선 | `chatLog.tsx`, `chatMessage.tsx`, `messageBubble.tsx` |
| 입력칸, 음성 입력 | `chatComposer.tsx`, `hooks/speech/useSpeechInput.ts` |
| 고정 답변과 빠른 답 | `constants/chat.ts` |
| 대화, 카드 상태 | `stores/sessionStore.ts` |
| 서류 카드 | `components/card/documentCard*.tsx`, `documentChart*.tsx` |
| 안전 카드, 첫 문장 | `components/card/safety*.tsx`, `hooks/card/useFirstSentence.ts` |
| 지원 카드 | `components/card/helpCard*.tsx` |
| 카드 모아보기 | `components/card/cardCollection.tsx` |

## 카드

- 서버 카드와 가상 카드를 `utils/card/toChatCards.ts`에서 같은 모양으로 맞춘다.
- 카드 종류는 `isDocumentCard`, `isSafetyCard`로 구분한다.
- 같은 카드가 다시 오면 새 내용으로 바꾸고, 이용자가 보던 첫 문장은 지킨다(`keepFirstSentence.ts`).
- 순서는 바꾸지 않는다. 다시 정렬하면 안전 카드가 아래로 내려갈 수 있다.

## 준비서

| 하는 일 | 파일 |
|---|---|
| 대화와 카드로 내용 만들기 | `utils/prep/makePrepSheet.ts` |
| 크게 보고 고치기 | `components/prep/prepViewer.tsx`, `prepChart.tsx` |
| 이미지 저장, 글로 복사 | `hooks/prep/usePrepExport.ts`, `utils/prep/saveAsImage.ts`, `makePrepText.ts` |

- 이용자가 고친 준비서는 새 내용으로 덮지 않고 지원만 더한다(`receivePrep`).
- 전화가 어렵다고 했으면 준비서에도 안전 상담 전화번호를 넣지 않는다.
- 모양을 바꾸면 저장한 이미지도 열어서 잘린 곳이 없는지 본다.

## 구와 동

처음에는 묻지 않고 서류 카드의 `신청하는 곳`에서 고르게 한다(`components/region/`). 고르지 않으면 서울 전체(`11000`)로 보낸다. 브라우저 위치는 쓰지 않는다.

## 가상 응답

`mocks/mockChat.ts`가 서버와 같은 순서로 이벤트를 보낸다.

- 주제 찾기는 `mockTopics.ts`. 위에 있는 주제가 먼저 잡히므로 안전 주제를 아래로 내리지 않는다.
- 주제별 답은 `mockTopicReplies.ts`, 서류 카드는 `mockDocumentCards.ts`, 안전 카드는 `mockSafetyCard.ts`.
- 기관 이름과 번호는 실제로 확인한 값만 넣고 출처와 확인일을 적는다.

## 실제 서버 연결

1. `backend`에서 `uvicorn app.main:app`을 켠다.
2. `frontend/.env.local`에 `NEXT_PUBLIC_USE_MOCK=0`을 적고 개발 서버를 다시 켠다.
3. 서버 주소가 다르면 `BACKEND_URL`을 바꾼다.
4. AI 답까지 보려면 루트 `.env`의 `LLM_API_KEY`, AI 멈춤 시연에는 서버의 `DEMO_MODE=1`이 필요하다.

필드가 바뀌면 `backend/app/schemas/`를 고치고 `export_schema.py`로 `types/api.ts`를 다시 만든 뒤, 가상 응답도 같은 모양으로 맞춘다.
