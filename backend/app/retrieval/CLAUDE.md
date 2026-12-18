# retrieval: 의미 검색, 지식 그래프, 조건 확인

명세: `docs/specs/05_에이전트명세서.md` §5.

1. **의미 검색**: `multilingual-e5-small`. 질의는 `"query: "`, 문서는 `"passage: "` 접두어를 붙인다. 벡터는 `data/clean/*.npy`에 미리 계산한다.
2. **지식 그래프**: 상황 표현 → 뜻 → 필요한 도움 → 지원 제도(`kg_concept`, `kg_edge`).
3. **조건 확인**: 지원 조건과 대화에서 나온 사실을 코드로 비교해 `met / unknown / not_met`을 낸다.

- 이름, 기관, 전화번호, 서류는 **DB 원본 그대로** 돌려준다.
- `reason_path`는 추천 이유로 보여 주므로 항상 채운다.

## 조건 규칙

조건 문장은 `support_condition` 표, 비교 규칙은 `data/kg/support_condition_rules.json`에 `{서비스 ID: {조건 ID: 규칙}}`으로 둔다. 자격을 확정하지 않고, 다음은 모두 `unknown`이다.

- 값이 없거나 자료형·단위가 다르거나 `conflicted: true`인 경우
- 규칙을 등록하지 않은 조건
- 조건 문구가 바뀌어 `condition_sha256`이 맞지 않는 조건

`facts`에는 확인된 값만 `{"rental_deposit": {"value": 10000000, "unit": "KRW"}}`처럼 보낸다. 월급으로 소득 비율을 추산하지 않는다. 비율은 48%를 `48`로, 원화와 차량 수는 음수가 아닌 정수로 보낸다.

| 입력 키 | 값의 정의 | 단위 |
|---|---|---|
| `emergency_household_income_pct` | 긴급복지 기준으로 산정한 가구 소득의 기준 중위소득 대비 비율 | `percent` |
| `recognized_household_income_pct` | 기초생활보장 기준 소득인정액의 기준 중위소득 대비 비율 | `percent` |
| `youth_household_income_pct` | 청년월세 지원 기준 청년가구 소득의 기준 중위소득 대비 비율 | `percent` |
| `seoul_voucher_assessed_income_pct` | 서울형 주택바우처 기준 소득평가액의 기준 중위소득 대비 비율 | `percent` |
| `rental_deposit` | 현재 임대 계약에서 확인한 보증금 | `KRW` |
| `max_vehicles_owned_by_household_member` | 조사대상 가구원별 소유 차량 수 중 최대값 | `vehicles` |
