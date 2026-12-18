---
name: frontend-design
description: 말콩 화면의 색, 글자, 문구, 간격, 카드와 준비서 모양, 말콩 캐릭터, 접근성 기준. frontend 화면을 새로 그리거나 스타일, 문구, 토큰, 애니메이션을 바꿀 때 사용한다.
---

# 화면 디자인

버튼과 카드 문구는 `docs/specs/persona.md`와 `docs/specs/02_디자인명세서.md` 1절의 고정 문구를 그대로 쓴다.

## 색

색은 `src/styles/tokens.css`에만 정의한다. Tailwind 기본 색은 꺼 두어서 `bg-red-500`을 써도 아무 색이 나오지 않는다.

| 토큰 | 쓰는 곳 |
|---|---|
| `pea-400`, `pea-500` | 메인 버튼과 눌렀을 때. 글자는 검정 |
| `pea-50`~`pea-200` | 말콩 쪽 배경, 강조 칩 |
| `pea-700` | 연한 배경 위의 아이콘 |
| `gray-900` | 모든 글자, `빨리 나가기` |
| `gray-25`~`gray-300` | 배경, 선, 테두리 |
| `emergency-*` | `지금 위험해요`와 긴급 안내에만 |
| `notice-50` | 조심스러운 알림 |
| `portal-*` | 시작 화면(가상 복지 누리집)에만 |
| `wood-*` | 준비서 클립보드 |

## 글자

- 글자색은 `text-gray-900`. 보조 글자도 회색을 쓰지 않고 크기와 굵기로 구분한다.
- 크기는 `text-headline`, `text-display`, `text-title-lg`, `text-title`, `text-body-lg`, `text-body`, `text-caption`, `text-badge`.
- 크기 토큰을 추가하면 `src/utils/cn.ts`의 `font-size` 목록에도 넣는다. 빠뜨리면 `cn()`이 글자색으로 착각해 둘 중 하나를 지운다.
- 글꼴은 Pretendard 하나만 쓴다.

## 문구

- `~해요`로 짧게 쓴다. 공감은 한 문장을 넘기지 않는다.
- 영어와 가운데 점을 쓰지 않는다. 나열은 쉼표로 한다.
- 제목 위에 작은 소제목을 달지 않는다.
- 단정하지 않는다.

| 쓰지 않는다 | 이렇게 쓴다 |
|---|---|
| 받을 수 있는 지원 | 확인해 볼 지원 |
| 폭력입니다 | 폭력일 수 있어요 |
| 신고하세요 | 바로 도움을 요청해요 |
| 오류가 발생했습니다 | 지금은 답을 가져오지 못했어요. 잠시 뒤에 다시 시도해 주세요 |

- 실패를 알릴 때는 다음에 할 수 있는 일을 같이 적는다.
- 기관 이름과 번호는 원본 그대로 쓰고 `components/card/sourceTag.tsx`로 출처와 확인일을 단다.

## 이미 있는 요소

새로 만들기 전에 먼저 본다.

| 필요한 것 | 파일 |
|---|---|
| 버튼(`primary`, `outline` / `sm`, `md`) | `common/inputs/button.tsx` |
| 아이콘 버튼, 체크박스 | `common/inputs/iconButton.tsx`, `checkbox.tsx` |
| 칩(`pea`, `gray`, `notice`, `outline`) | `common/feedback/chip.tsx` |
| 가운데 창, 확인 창 | `common/feedback/modal.tsx`, `confirmModal.tsx` |
| 채팅을 덮는 창 | `chat/chatSheet.tsx` |
| 카드 틀, 외부 링크 | `common/display/card.tsx`, `externalLink.tsx` |
| 불러오기 실패 | `common/feedback/loadError.tsx` |

아이콘은 `lucide-react`를 쓰고 글자가 함께 있으면 `aria-hidden`을 붙인다.

## 화면별 모양

- 시작 화면은 공공 누리집처럼 보이되 실제 기관의 로고와 인증 마크를 쓰지 않는다. 시연용 가상 화면이라는 표시를 지우지 않는다.
- 서류 카드와 준비서는 들고 가는 종이다. 표 양식으로 그리고, 준비서는 갈색 클립보드(`components/prep/clipboard.tsx`)에 끼운다.
- 안전 카드는 서류 카드 위에 오지만 조용하다. 빨강, 경고 아이콘, 팝업, 소리를 쓰지 않고 카드 안에 폭력이나 피해라는 말을 적지 않는다.

## 말콩

캐릭터 그림은 시작 화면의 채팅 입구(`components/portal/malkongInvite.tsx`)에만 작은 정지 그림으로 쓴다. 채팅 화면에는 넣지 않는다.

## 반응형과 접근성

- 360px 폭부터 깨지지 않게 만든다. `2xs`는 360px, `xs`는 480px, 세로가 짧은 화면은 `short:`.
- 창이 열렸을 때의 모양은 `sheet-open:`, `modal-open:`을 쓴다(`styles/utilities.css`).
- 큰 글씨를 켜도 글자가 잘리지 않게 높이를 고정하지 않는다.
- 누르는 것은 `button`이나 `a`로 만든다. 창은 `useDialogFocus`로 포커스를 옮기고 닫으면 되돌린다.
- 명암비는 4.5:1 이상, 색만으로 뜻을 전하지 않는다.
- 소리를 자동으로 재생하지 않는다.
- 움직임 줄이기를 켠 기기에서는 `globals.css`가 애니메이션을 멈춘다. 움직임으로만 알리는 정보를 만들지 않는다.
