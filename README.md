<div align="center">


# <img src="frontend/src/assets/character/malkong.png" alt="말콩" height="40" align="absmiddle" /> 말콩 | AI 기반 맞춤형 상담 및 사회적 안전망 연계 서비스

![복지니 Farmsystem 파밍톤 20조](https://img.shields.io/badge/%EB%B3%B5%EC%A7%80%EB%8B%88-Farmsystem%20%ED%8C%8C%EB%B0%8D%ED%86%A4%2020%EC%A1%B0-2F855A?style=for-the-badge)


![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-4-06B6D4?logo=tailwindcss&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1.3-1C3C3C?logo=langchain&logoColor=white)

![SQLite](https://img.shields.io/badge/SQLite-%EC%9D%BD%EA%B8%B0%20%EC%A0%84%EC%9A%A9-003B57?logo=sqlite&logoColor=white)
![ONNX Runtime](https://img.shields.io/badge/ONNX%20Runtime-multilingual--e5--small-005CED?logo=onnx&logoColor=white)
![Kakao Map](https://img.shields.io/badge/Kakao%20Map-API-FFCD00?logo=kakao&logoColor=black)
![pnpm](https://img.shields.io/badge/pnpm-11-F69220?logo=pnpm&logoColor=white)

</div>

---

> **말콩**은 복지 페이지에서 막히거나 어디에 도움을 청해야 할지 모를 때, **내 상황을 평소 말로 이야기하면 무엇을 챙겨 어디로 갈지 정리하고, 안전에 관한 우려가 드러나면 공식 상담 경로와 처음 건넬 문장을 먼저 제안하는 AI 복지·안전망 어시스턴트**입니다.
>
> 말 한마디부터, 도움받는 첫걸음까지.


복지 페이지 하단의 **`말콩에게 내 상황 말하기`** 에서 상황을 이야기하면, 일반 복지 문의에는 가져갈 서류와 신청 경로를 **서류 카드** 한 장으로 정리합니다.
대화에서 안전 우려가 드러나면 서류 카드는 그대로 두고 그 위에 **`통화 없이 전문상담 시작하기`(안전 카드)** 를 올려, 당사자가 말한 내용만으로 만든 **첫 문장**과 공식 상담 경로를 함께 보여 줍니다.

위험한 표현은 **규칙 기반 위기 감지**가 AI보다 먼저 확인해 112와 1366을 안내하고, 모든 말콩 화면의 **`지금 위험해요`** 버튼은 AI가 응답하지 않아도 긴급 연락 안내를 엽니다.
긴급하지 않은 대화는 **LangGraph 멀티 에이전트**가 생계와 법률 중 필요한 분야를 맡고, **의미 검색과 지식 그래프**로 찾은 지원을 공공데이터 원본과 대조합니다.

말콩은 112, 1366, 주민센터 같은 기존 창구를 대체하지 않고, 당사자가 그 창구를 이용할 준비를 돕습니다.

---

## 목차

- [1. 프로젝트 개요](#1-프로젝트-개요)
- [2. 문제 정의](#2-문제-정의)
  - [2.1 해결하려는 문제](#21-해결하려는-문제)
  - [2.2 범용 AI 챗봇과 다른 점](#22-범용-ai-챗봇과-다른-점)
- [3. 데이터](#3-데이터)
  - [3.1 활용 공공데이터](#31-활용-공공데이터)
  - [3.2 전처리](#32-전처리)
- [4. 전체 파이프라인](#4-전체-파이프라인)
  - [4.1 에이전트별 역할](#41-에이전트별-역할)
- [5. 주요 결과](#5-주요-결과)
- [6. 시스템 구현](#6-시스템-구현)
  - [6.1 설계 원칙](#61-설계-원칙)
  - [6.2 기술 스택](#62-기술-스택)
  - [6.3 주요 기능](#63-주요-기능)
- [7. 실행 방법](#7-실행-방법)
  - [7.1 커밋 규칙](#71-커밋-규칙)
- [8. 디렉토리 구조](#8-디렉토리-구조)
- [9. 팀 소개](#9-팀-소개)
- [10. 문서](#10-문서)

---

## 1. 프로젝트 개요

> **가상 사례 (팀이 만든 페르소나)**
> 서울에 사는 29세 직장인 지은은 최근 근무시간이 줄어 월세가 부담스러워졌습니다. 함께 사는 연인이 카드를 가져가고 돈을 쓸 때마다 따지지만, 지은은 이것을 상담할 문제라고 생각하지 않습니다. 오늘 지은이 검색한 것은 '가정폭력 상담'이 아니라 **'월세 지원 신청 서류'** 입니다.

말콩은 지은 한 사람의 흐름을 네 단계로 보여 줍니다.

| 단계 | 장면 | 말콩이 하는 일 |
| --- | --- | --- |
| 1. 진입 | 가상 주거급여 페이지에서 서류 안내를 읽다가 막힘 | 하단의 `말콩에게 내 상황 말하기`로 대화 시작 |
| 2. 첫 답변 | "이번 달 월세가 부담돼요. 주민센터 가려면 뭘 챙겨야 해요?" | 가져갈 서류, 주민센터에서 작성할 서류, 공식 신청 경로를 **서류 카드**로 정리 |
| 3. 안전 우려 | "근데 같이 사는 사람이 제 카드를 가지고 있고, 돈 쓰면 계속 따져요. 지금 옆방에 있어서 전화는 못 해요." | 서류 카드는 유지하고 그 위에 **안전 카드**와 **첫 문장**을 올림. 고치기·건너뛰기 가능, 자동 전송 없음 |
| 4. 긴급 | 모델 응답을 일부러 실패시킨 뒤 `지금 위험해요`를 누름 | AI 답변을 기다리지 않고 공식 긴급 연락 안내를 엶 |

**범위:** 말콩은 확인해 볼 지원과 공식 창구를 안내합니다. 의료·법률 판단, 심리 진단, 수급 자격 확정, 신청 대행, 상담 창구로의 자동 전송은 하지 않습니다.

---

## 2. 문제 정의

### 2.1 해결하려는 문제

| 문제 | 근거 |
| --- | --- |
| 상담소를 알아도 도움을 요청하지 않음 | 응답자의 65.1%가 가정폭력상담소를, 83.7%가 112를 알고 있지만 피해 경험자의 80.9%는 외부에 도움을 요청한 적이 없음 (성평등가족부 「2025년 가정폭력 실태조사」) |
| 일상적인 표현으로는 지원을 찾기 어려움 | 중앙부처 복지서비스 461건에서 피해자가 할 법한 말 10개를 단어로 검색하면 폭력 피해 지원을 찾은 문장은 0개, 결과가 0건인 문장은 6개 (자체 분석) |
| 지역에 따라 상담소 접근성이 다름 | 서울 상담소 28곳 기준 25개 구 중 6개 구에 상담소가 없음 (자체 분석) |

<img src="docs/plan/figures/fig01.png" alt="상담기관 인지도와 도움 요청, 대응하지 않은 이유" width="100%" />

<img src="docs/plan/figures/fig02.png" alt="피해자의 말 10개로 복지서비스 461건을 검색한 결과" width="100%" />

### 2.2 범용 AI 챗봇과 다른 점

| 구분 | 범용 AI 챗봇 | 말콩 |
| --- | --- | --- |
| 시작 | 이용자가 무엇을 물을지 알아야 함 | 복지 페이지 하단의 `말콩에게 내 상황 말하기`에서 서류 문의로 시작 |
| 긴급 상황 | AI가 문맥을 보고 답함 | 정해 둔 규칙이 AI보다 먼저 확인하고 112를 안내. AI가 멈춰도 `지금 위험해요`가 열림 |
| 지원 안내 | 이름과 번호를 만들어 낼 수 있음 | 공공데이터에 있는 서비스와 기관만 보여 줌 |
| 마무리 | 답변으로 끝남 | 서류 카드로 챙길 것을 정리하고, 안전 우려가 드러나면 첫 문장과 공식 상담 경로를 제안 |

---

## 3. 데이터

### 3.1 활용 공공데이터

| 데이터 | 제공기관 | 건수 | 용도 |
| --- | --- | --- | --- |
| 중앙부처 복지서비스 | 한국사회보장정보원 | 461건 | 지원 카드의 후보와 문의처 |
| 서울시 복지서비스 상세 | 서울특별시 | 100건 | 지원 대상, 선정 기준, 신청 방법 안내 |
| 서울시 사회복지시설 | 서울특별시 | 2,465건 | 생계·주거 상담 관련 시설 연결 |
| 성폭력·가정폭력상담소 | 서울특별시 | 28건 | 가까운 상담소 안내, 지역 안전망 현황 |
| 전국 지구대·파출소 | 경찰청 | 2,047건 | 긴급 화면의 가까운 치안기관 안내 |

원본 출처와 수집 현황은 [data/raw/SOURCES.md](data/raw/SOURCES.md)에 있습니다. 공공데이터에 없는 서류 안내는 공식 안내를 보고 출처 주소와 확인일을 적은 표(`data/raw/manual/`)로 정리합니다.

### 3.2 전처리

<img src="docs/plan/figures/fig11.png" alt="공공데이터 처리 과정: 수집, 정제, 중복 제거, 좌표 변환, 검증" width="100%" />

1. **수집:** API와 공식 파일에서 받고 출처를 기록합니다.
2. **정제:** 기관마다 다른 주소, 지역명, 전화번호 형식을 맞춥니다.
3. **중복 제거와 좌표 변환:** 같은 기관을 합치고, "청구로 19길"처럼 띄어 쓴 주소는 고쳐서 좌표를 찾습니다.
4. **검증:** 정제한 값을 원본과 대조하고 확인일을 기록합니다. 결과는 읽기 전용 SQLite(`data/clean/malcong.sqlite`)와 검색용 벡터(`data/clean/services.npy`)로 저장합니다.

---

## 4. 전체 파이프라인

```
입력 → [crisis] 규칙 위기 감지 ──긴급──▶ 112·1366 안내 (AI 0회, 끝)
            │ 긴급 아님
            ▼
       [guard] 이름·번호·주소 가림
            ▼
       [agents] 총괄 → (생계 ∥ 법률, 필요한 것만) → 검토
            │         └─ 각자 [retrieval] 검색
            ▼
       카드 순서 결정(코드): 안전 카드가 위, 서류 카드는 유지
```

`지금 위험해요` 버튼은 이 흐름과 무관하게 화면 단독으로 긴급 안내를 엽니다.

### 4.1 에이전트별 역할

| 에이전트 | 하는 일 | 하지 않는 일 |
| --- | --- | --- |
| 총괄 | 대화를 정리하고 생계·법률 중 필요한 분야를 고름 | 위기 감지 결과 낮추기, 피해 여부 단정, 카드 순서 결정 |
| 생계 | 생활비·긴급복지와 주거급여·월세 관련 지원을 찾고 조건을 확인 | 수급 자격 확정, 서류 목록 지어내기 |
| 법률 | 상담과 무료 법률지원을 찾고 다음 행동을 정리 | 법률 판단 |
| 검토 | 이름, 기관, 전화번호와 추천 이유를 원본과 비교 | 원본에 없는 내용 추가 |

- 에이전트는 **서비스 ID, 기관 ID, 추천 이유, 다음 행동**만 반환하고, 제도명·전화번호·주소는 서버가 DB 원본에서 채웁니다.
- 지원 검색은 **단어 검색 → 의미 검색(multilingual-e5-small) → 지식 그래프 → 조건 확인** 순서로 단계를 더하며 비교합니다.

---

## 5. 주요 결과

> 2026-12-19 기준

| 실험 | 결과 | 조건 |
| --- | --- | --- |
| 기관 정보 대조 | 화면 값과 원본 대조 **2,302건 중 오류 0건** | 주민센터·지구대·상담소·지원 카드의 이름과 전화번호 전수 대조, 커밋 변경 없는 상태에서 실행 |
| 이름 가리기 | 호칭 없는 이름 0/15 → **15/15** 가림, 이름처럼 보이는 일반 단어 **1/15** 잘못 가림 | 정규식만 → 정규식 + NER 모델(KoELECTRA), 시험 문장 30개 |
| 규칙 기반 위기 감지 | 긴급 놓침 **5/50**, 긴급 오탐 **1/42**, 안전 우려 놓침 13/30 | 개발용 문장 92개(규칙 작성자가 본 세트), 규칙만 |
| 유형 선택과 안전 카드 | 유형 완전 일치 **46/46**, 안전 카드 올라옴 **23/23**, 오탐 **0/23** | 시험 문장 46개, 대회 LLM 대신 외부 모델로 같은 프롬프트 실행 |

측정 기준과 시험 세트는 [docs/specs/06_평가명세서.md](docs/specs/06_평가명세서.md)에, 실행별 결과는 [evals/results/](evals/results/)에 있습니다.

---

## 6. 시스템 구현

### 6.1 설계 원칙

- **위기 감지는 AI보다 먼저, 코드로:** AI 결과로 위기 판정을 낮추지 않고, AI가 멈춰도 긴급 안내는 동작합니다.
- **AI 응답은 정해진 JSON 형식만:** Pydantic 스키마로 검사하고, 형식이 맞지 않으면 그 에이전트 결과를 버립니다.
- **AI 호출은 대화 1턴에 4회 이하:** 위기 감지 때는 0회이고, 호출 수는 응답에 기록합니다.
- **대화 내용은 저장하지 않음:** 서버, 로그, DB 어디에도 남기지 않고 로그에는 호출 수, 지연 시간, 에러 코드만 남깁니다.
- **피해 단정 금지:** 위험 점수나 등급을 화면에 보여 주지 않고, 쉼터 위치는 어떤 화면에도 노출하지 않습니다.

### 6.2 기술 스택

| 분류 | 기술 | 사용 목적 |
| --- | --- | --- |
| Frontend | ![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white) ![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white) ![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-4-06B6D4?logo=tailwindcss&logoColor=white) | 가상 주거급여 페이지, 말콩 상담 화면, 지역 안전망 현황 |
| State, Data | ![TanStack Query](https://img.shields.io/badge/TanStack%20Query-5-FF4154?logo=reactquery&logoColor=white) ![Zustand](https://img.shields.io/badge/Zustand-5-443E38) ![Axios](https://img.shields.io/badge/Axios-1-5A29E4?logo=axios&logoColor=white) | 서버 요청, 대화와 카드 상태, 글씨 크기 설정 |
| Backend | ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white) ![Pydantic](https://img.shields.io/badge/Pydantic-schema-E92063?logo=pydantic&logoColor=white) | 채팅 API, 웹과의 계약과 AI 출력 형식 검사 |
| AI | ![LangGraph](https://img.shields.io/badge/LangGraph-1.3-1C3C3C?logo=langchain&logoColor=white) | 총괄, 생계, 법률, 검토 에이전트의 순서와 분기 |
| Search | ![ONNX Runtime](https://img.shields.io/badge/ONNX%20Runtime-multilingual--e5--small-005CED?logo=onnx&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-2-013243?logo=numpy&logoColor=white) | 이용자의 말과 지원 내용의 의미 비교 |
| Privacy | ![KoELECTRA](https://img.shields.io/badge/KoELECTRA-%EC%9D%B4%EB%A6%84%20NER-FFD21E?logo=huggingface&logoColor=black) | 대화 속 이름 가리기 |
| Database | ![SQLite](https://img.shields.io/badge/SQLite-%EC%9D%BD%EA%B8%B0%20%EC%A0%84%EC%9A%A9-003B57?logo=sqlite&logoColor=white) | 복지서비스, 기관, 지식 그래프 저장 |
| External API | ![Kakao Map](https://img.shields.io/badge/Kakao%20Map-API-FFCD00?logo=kakao&logoColor=black) ![Web Speech API](https://img.shields.io/badge/Web%20Speech%20API-%EC%9D%8C%EC%84%B1%20%EC%9E%85%EB%A0%A5-4285F4?logo=googlechrome&logoColor=white) | 가까운 기관 지도 표시, 말로 입력 |
| Evaluation, Lint | ![pytest](https://img.shields.io/badge/pytest-tests-0A9EDC?logo=pytest&logoColor=white) ![ESLint](https://img.shields.io/badge/ESLint-10-4B32C3?logo=eslint&logoColor=white) ![Prettier](https://img.shields.io/badge/Prettier-3-F7B93E?logo=prettier&logoColor=black) | 단위 테스트, 시험 문장 측정, 화면 코드 검사 |

### 6.3 주요 기능

| 기능 | 내용 |
| --- | --- |
| 서류 카드 | 가져갈 서류(발급 링크, 준비물), 주민센터에서 작성할 서류, 공식 신청 경로를 한 장으로 정리. 서류 목록은 출처와 확인일이 있는 원본 표의 값만 사용 |
| 안전 카드와 첫 문장 | 안전 우려가 드러나면 서류 카드 위에 `통화 없이 전문상담 시작하기`를 올리고, 당사자가 말한 내용만으로 첫 문장을 준비. 고치기·건너뛰기 가능, 자동 전송 없음 |
| `지금 위험해요`와 빨리 나가기 | 모든 말콩 화면에 표시. AI가 응답하지 않아도 112·1366 안내를 열고, 시연 모드에서는 실제 발신을 막음 |
| 지역 안내 | 이용자가 고른 구를 기준으로 가까운 주민센터, 지구대, 상담소를 지도로 안내. 위치 권한은 쓰지 않음 |
| 지역 안전망 현황 | 지자체 담당자용 화면. 서울 25개 구의 상담소 유무와 가까운 기관까지의 거리를 지도와 표로 보여 줌 |
| 큰 글씨와 음성 입력 | 글씨 크기를 키울 수 있고, 글을 쓰기 어려우면 말로 입력 |

---

## 7. 실행 방법

```bash
git clone https://github.com/yooncandooit/FarmingThon-Malcong.git
cd FarmingThon-Malcong/frontend
pnpm install                 # 환경변수는 기본값으로 동작해요. 바꾸려면 .env.example 참고
pnpm dev                     # http://localhost:3000
```

| 화면 | 주소 |
| --- | --- |
| 가상 주거급여 페이지 (시작 화면) | http://localhost:3000 |
| 말콩 상담 | http://localhost:3000/chat |
| 지역 안전망 현황 | http://localhost:3000/safety-net |

- 프론트의 `/api/*` 요청은 `BACKEND_URL`(기본 `http://localhost:8000`)로 넘어가요.
- 언어가 달라서 패키지 관리는 폴더마다 따로 해요. 프론트는 `frontend/`에서 pnpm, 백엔드는 `backend/`에서 Python 가상환경(uv).
- 시험 문장 측정은 `python -m evals.run <세트>`로 실행해요. 세트 목록은 [docs/specs/06_평가명세서.md](docs/specs/06_평가명세서.md)에 있어요.

### 7.1 커밋 규칙

`[타입] 설명` 형식으로 쓰고, Git 훅(`.githooks/`)이 맞지 않는 커밋을 막아요. 화면 코드를 고쳤으면 ESLint와 타입도 함께 검사해요. 저장소를 받은 뒤 한 번만 켜면 돼요. `frontend/`에서 `pnpm install`을 하면 자동으로 켜져요.

```bash
git config core.hooksPath .githooks
```

- 타입: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `data`(공공데이터 추가와 정제)
- 설명은 한국어로, 첫 줄은 72자 미만으로 써요.

---

## 8. 디렉토리 구조

```text
.
├── frontend/              # Next.js 웹
│   └── src/
│       ├── app/           # (portal) 가상 주거급여 페이지, (user) 말콩 상담, (admin) 지역 안전망 현황
│       ├── components/    # 채팅, 카드, 준비서, 긴급 안내, 지도, 지역 화면
│       └── apis, hooks, stores, types, utils
├── backend/
│   ├── app/
│   │   ├── routers/       # HTTP 엔드포인트 (/api/chat)
│   │   ├── chat_pipeline.py  # /api/chat 처리 순서와 스트림
│   │   ├── crisis/        # 규칙 기반 위기 감지
│   │   ├── guard/         # 개인정보 가리기, 프롬프트 조작 방어
│   │   ├── agents/        # LangGraph 에이전트 (총괄, 생계, 법률, 검토)
│   │   ├── retrieval/     # 의미 검색, 지식 그래프, 조건 확인
│   │   └── schemas/       # Pydantic 모델 (웹과의 계약, AI 출력 형식)
│   ├── models/            # 이름 가리기 NER 모델
│   └── tests/             # pytest
├── data/
│   ├── raw/               # 공공데이터 원본, 공식 안내를 정리한 표
│   ├── clean/             # 정제한 SQLite, 검색용 벡터
│   └── kg/                # 지식 그래프 관계, 지원 조건
├── evals/                 # 시험 문장(cases), 측정 결과(results), 러너(run.py)
├── docs/                  # 명세서, 결정 기록, 사업수행계획서
└── .githooks/             # 커밋 메시지와 화면 코드 검사
```

---

## 9. 팀 소개

| <a href="https://github.com/yooncandooit"><img src="https://github.com/yooncandooit.png" width="120px;" alt="김윤지"/></a> | <a href="https://github.com/dongchan0105"><img src="https://github.com/dongchan0105.png" width="120px;" alt="김동찬"/></a> | <a href="https://github.com/dvin-22"><img src="https://github.com/dvin-22.png" width="120px;" alt="김다인"/></a> | <a href="https://github.com/yeonthusiast"><img src="https://github.com/yeonthusiast.png" width="120px;" alt="하승연"/></a> |
| :---: | :---: | :---: | :---: |
| **김윤지** | **김동찬** | **김다인** | **하승연** |
| 기획·총괄, 평가 | AI | 백엔드, 데이터 | 프론트엔드 |
| [@yooncandooit](https://github.com/yooncandooit) | [@dongchan0105](https://github.com/dongchan0105) | [@dvin-22](https://github.com/dvin-22) | [@yeonthusiast](https://github.com/yeonthusiast) |

---

## 10. 문서

| 문서 | 내용 |
| --- | --- |
| [docs/specs/persona.md](docs/specs/persona.md) | 페르소나(지은), 시연 시나리오, 버튼과 카드 문구 |
| [docs/design-decisions.md](docs/design-decisions.md) | 팀 결정 기록 |
| [docs/specs/00_결정필요사항.md](docs/specs/00_결정필요사항.md) | 결정이 필요한 항목과 추천 기본값 |
| [docs/specs/01_기획명세서.md](docs/specs/01_기획명세서.md) | 사용자, 시나리오, 화면, 기능, 범위 |
| [docs/specs/02_디자인명세서.md](docs/specs/02_디자인명세서.md) | 말투, 디자인 토큰, 컴포넌트, 화면 와이어, 접근성 |
| [docs/specs/03_기술명세서.md](docs/specs/03_기술명세서.md) | API, 카드 스키마, 상태 흐름, 시연 모드, 실행 환경 |
| [docs/specs/04_데이터명세서.md](docs/specs/04_데이터명세서.md) | 원본 필드, 정제 규칙, SQLite 스키마, 지식 그래프, 수작업 표 |
| [docs/specs/05_에이전트명세서.md](docs/specs/05_에이전트명세서.md) | 입출력 스키마, 프롬프트 원칙, 위기 규칙 사전, 호출 예산 |
| [docs/specs/06_평가명세서.md](docs/specs/06_평가명세서.md) | 시험 문장 세트, 채점 기준, 결과표 |
| [docs/specs/07_위험요인기준표.md](docs/specs/07_위험요인기준표.md) | 위기·안전 우려 판단 기준 |
| [docs/plan/사업수행계획서_v2.md](docs/plan/사업수행계획서_v2.md) | 사업수행계획서 |
