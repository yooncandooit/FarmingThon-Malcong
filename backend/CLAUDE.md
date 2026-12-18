# backend: FastAPI 서버

명세: `docs/specs/03_기술명세서.md`, `05_에이전트명세서.md`.

```
app/
  main.py          앱과 라우터 등록
  routers/         HTTP 엔드포인트만. 로직은 아래 모듈에
  chat_pipeline.py /api/chat 처리 순서와 스트림
  schemas/         Pydantic 모델. 웹과의 계약, LLM 출력 형식
  crisis/ guard/ agents/ retrieval/   각 폴더의 CLAUDE.md
```

`/api/chat`은 위기 감지 → 가리기 → 에이전트 → 카드 정렬 순서로 처리한다. 이 순서를 바꾸지 않는다.

## 규칙

- 서버에 세션과 대화를 저장하지 않는다. 대화 상태는 요청마다 클라이언트가 보낸다.
- 로그에는 요청 id, 단계별 ms, 호출 수, 에러 코드만 남긴다. 예외 메시지에 본문이 섞이지 않게 한다.
- LLM은 반드시 `llm_client`로 부른다(호출 수, 타임아웃, 모델 교체를 한 곳에서). 실패하면 검색 결과만으로 카드를 만든다.
- 강제 실패 스위치는 `llm_client`에만 두고, 시연 모드가 아니면 무시한다(결정 G7).
- 응답 헤더는 `Cache-Control: no-store`.
- 키는 환경변수로만 읽고 `.env.example`에 이름을 둔다.
- `data/clean/malcong.sqlite`는 읽기 전용으로 연다.
- 스키마를 바꾸면 `scripts/export_schema.py`로 웹 타입을 다시 만든다.
- 테스트는 `pytest`. 위기 감지와 가리기는 단위 테스트를 반드시 둔다.
