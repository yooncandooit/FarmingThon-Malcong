# crisis: 규칙 기반 위기 감지

**LLM과 네트워크를 절대 쓰지 않는다.** 기준: `docs/specs/07_위험요인기준표.md`, `05_에이전트명세서.md` §2.

```python
def detect(text: str, history: list[str] | None = None) -> Detection
# Detection(level: "urgent"|"concern"|"none", category, types, matched, no_call)
# 응답에는 Detection.to_api()만 나간다. matched와 types는 로그와 응답에 넣지 않는다.
```

- **urgent**: 112·1366 안내. 자살·자해는 109와 1366(결정 B2). 이후 어떤 단계도 낮출 수 없다.
- **concern**: 안전 카드가 맨 위(결정 B7). 총괄 LLM은 규칙이 놓친 것을 올리기만 한다.
- **no_call**: 단계와 별개이고, 대화 끝까지 유지한다(결정 B8).

## 규칙

- 표현은 코드가 아니라 `rules.yaml`에 둔다. 띄어쓰기와 특수문자를 없앤 문장에 대조하므로, 짧은 말은 어미까지 붙여 써서 잘못 울리지 않게 한다('월세가 두 달' → '가두').
- 부정 표현("칼을 든 건 아니에요")은 긴급과 안전 우려에서 모두 뺀다(결정 B5). `거나·든지`로 이어진 말도 뒤의 부정을 같이 받고, 부정은 절 경계를 넘지 않는다.
- 이전 턴의 긴급 표현으로 다시 울리지 않는다(결정 B6).
- 긴급 표현을 바꾸면 화면 규칙(`detectCrisis.ts`)에도 같이 넣는다.
- 규칙을 더하면 `tests/test_crisis.py`에 문장을 추가한다. 놓침 0을 장담하지 않는다.
