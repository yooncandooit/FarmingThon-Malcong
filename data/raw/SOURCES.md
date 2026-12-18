# 원본 데이터 출처

> 내려받은 날짜: 2026-12-18 · 원본은 수정하지 않는다(정제 결과는 별도 저장).

| 파일 | 데이터셋 | 제공 | 건수 | 비고 |
|---|---|---|---|---|
| `police_stations_20251231.csv` | 경찰청_전국 지구대 파출소 주소 현황 ([15077036](https://www.data.go.kr/data/15077036/fileData.do)) | 공공데이터포털 | 2,047 | CP949. 전화번호 없음 |
| `seoul_sexual_violence_counseling_20250219.xlsx` | 서울시 성폭력피해상담소 정보 ([OA-15297](https://data.seoul.go.kr/dataList/OA-15297/F/1/datasetView.do)) | 서울 열린데이터광장 | 17 | 2025-02-19 기준 |
| `seoul_domestic_violence_counseling_20220101.xlsx` | 같은 페이지의 가정폭력상담소 정보 | 서울 열린데이터광장 | 37행 | 2022-01-01 기준(오래됨). 운영 상태 확인 필요 |
| `seoul_welfare_services_detail.csv` | 서울시 복지서비스 상세 정보(한국사회보장정보원) ([OA-23014](https://data.seoul.go.kr/dataList/OA-23014/S/1/datasetView.do)) | 서울 열린데이터광장 | 100 | CP949 |
| `seoul_welfare_facilities_list.csv` | 서울시 사회복지시설 목록 정보(한국사회보장정보원) ([OA-23024](https://data.seoul.go.kr/dataList/OA-23024/S/1/datasetView.do)) | 서울 열린데이터광장 | 2,465 | CP949 |
| `seoul_welfare_facilities_info.csv` | 서울시 사회복지시설 기본정보(한국사회보장정보원) (OA-23025) | 서울 열린데이터광장 | 2,465 | 주소·전화번호 포함 |
| `seoul_welfare_facility_type_codes.csv` | 서울시 사회복지시설 시설종류코드 정보 (OA-23028) | 서울 열린데이터광장 | 100 | 쉼터 등 제외 대상 판별용 |
| `national_welfare_services.json` | 한국사회보장정보원_중앙부처복지서비스 API (목록 `NationalWelfarelistV001`, 상세 `NationalWelfaredetailedV001`) | 공공데이터포털 | 461 | `backend/scripts/fetch_national_welfare.py`로 수집. 상세는 일일 호출 한도 때문에 나눠 받는 중(`detail_count` 참고). 2026-12-19 조건표(#43) 서비스 14개 상세 수집(`detail_count=14`) |

| `manual/seoul_dv_counseling_verified.csv` | 서울시 복지 누리집 "가정폭력피해자 지원" 가정폭력상담소 목록([559149](https://news.seoul.go.kr/welfare/archives/559149), 2026-04-21 수정) | 수작업(2026-12-18 확인) | 11 | 2022 자료 37행과 대조한 운영 확인표(결정#H1) |
| `admin_dong_population_20261130.csv` | 행정안전부_지역별(행정동) 성별 연령별 주민등록 인구수 ([15097972](https://www.data.go.kr/data/15097972/fileData.do)) | 공공데이터포털 | 3,620(서울 427) | CP949. 2026-11-30 기준, 2026-12-19 받음. `계` 열을 구별로 합산해 `population` 적재(#68, 결정 D2) |
| `manual/gu_offices.csv` | 서울특별시 누리집 [자치구](https://www.seoul.go.kr/seoul/autonomy.do) 구청 주소 | 수작업(2026-12-19 확인) | 25 | UTF-8. 구 코드·구 이름·구청 이름·도로명 주소. 좌표는 파이프라인이 주소검색으로 구함(#68) |
| `admin_dong_households_20261130.csv` | 행정안전부_지역별(행정동) 세대원수별 주민등록 세대수 ([15097974](https://www.data.go.kr/data/15097974/fileData.do)) | 공공데이터포털 | 3,620(서울 427) | CP949. 2026-11-30 기준, 2026-12-19 받음. 행정기관코드 10자리 = 동 코드(#42) |

## 아직 없는 것
- 행정안전부 주민등록 인구(서울 구별, 2026-11)

## #10 수작업 서류·비통화 채널 표 (2026-12-18 확인)

수작업 표는 위의 내려받은 원본과 달리 공식 근거를 요약해 편집한다. 실제 사람의 검수 전에는 `검수자`/`reviewer`를 비워 둔다. 빈 검수자는 검수 미완료를 뜻하며 배포·시연용 확정본으로 취급하지 않는다.

최종 독립 검수 예정자: **김윤지**(사용자 지정, 2026-12-18). 현재는 검수 예정이며, 실제 원문 대조·확인 결과를 받은 뒤 해당 행의 검수자 칸에 이름을 기록한다.

### 중앙부처 상세 확인 (T10-2)

`national_welfare_services.json`을 먼저 확인했다. 목록은 461건, `detail_count=0`이며 아래 3개 ID의 목록 행은 모두 존재한다. 신청방법·구비서류 상세는 수집되지 않아 아래 공식 안내로 보완한다. API 목록의 `onapPsbltYn=Y`는 현재 접수 중이라는 뜻으로 해석하지 않는다. 신규 수집기·DB 적재는 이번 범위에 포함하지 않는다.

| ID | 목록 확인 | 상세 부족분을 보완할 공식 근거 |
|---|---|---|
| `WLF00003201` | 주거급여(맞춤형 급여), 상세 없음 | [LH 주거급여](https://www.lh.or.kr/menu.es?mid=a10401050100): 준비물·현장 작성 서식·방문/복지로 신청 경로. [정부24 주거급여 신청 안내](https://www.gov.kr/mw/AA020InfoCappView.do?CappBizCD=16130000040&tp_seq=): 임차·대리신청 등 조건별 제출 구분 |
| `WLF00004661` | 청년월세 지원사업, 상세 없음. 목록 설명의 2026 신규 접수는 3/30~5/29 | [청년몽땅정보통 중앙정부 정책](https://youth.seoul.go.kr/infoData/youthPlcyInfo/view.do?key=2309160001&plcyBizId=20260319005400112218): 복지로 ID와 방문/온라인 경로 연결. [아산시 2026 시행안내](https://www.asan.go.kr/main/cms/?PageNo=1&category=&m_mode=view&no=131&pds_no=2026032415594725390&tb_nm=city_news_notice): 작성 서식·계약/이체/가족 증빙. [봉화군 2026 안내](https://www.bonghwa.go.kr/portal/board/post/view.do?bcIdx=100&idx=201620&mid=0201010000): 최근 3개월 월세 증빙·상황별 부채 자료 보완 |
| `WLF00003180` | 긴급복지 생계지원, 상세 없음. 온라인 신청 표시 N | [법제처 긴급지원 절차](https://m.easylaw.go.kr/MOB/CsmInfoRetrieve.laf?ccfNo=1&cciNo=1&cnpClsNo=2&csmSeq=90): 말이나 서면으로 지원 요청 가능. [서초구 국가긴급복지지원](https://www.seocho.go.kr/site/seocho/04/10402090601002016101209.jsp): 동 주민센터·구청·129 경로와 확인 단계의 서식·증빙 예시 |

발급 경로는 [대법원 전자가족관계등록시스템](https://efamily.scourt.go.kr/index.jsp)의 가족관계증명서, [정부24 차상위계층 확인서 안내](https://plus.gov.kr/search/searchdtl/?srvcId=13520000098&typeSn=01)를 확인했다. 임대차계약서·신분증·은행 통장/이체내역에는 통합 공공 발급 주소가 없으므로 임의 링크를 만들지 않는다. 현장 작성 서식은 공식 서식 안내 페이지로 연결하고 발급 문서와 구분한다.

### 적용 범위와 검수 시 주의

- 주거급여는 임차·자가·무상사용·대리신청의 서류가 다르다. 상황별 서류를 모두에게 필수로 요구하지 않고 추가 서류의 최종 확인 기관을 주민센터로 표시한다.
- 청년월세는 중앙정부 `WLF00004661`이다. 사용자가 선택한 현재 기준으로 2026년 5월 29일 16시 신규 접수 종료를 표시했다. 서류와 방문·온라인 경로는 2026년 참고용으로 표시하고, 다음 접수는 새 공고를 확인하도록 안내한다. [복지로 사업 상세](https://www.bokjiro.go.kr/ssis-tbu/twataa/wlfareInfo/moveTWAT52011M.do?wlfa=&wlfareInfoId=WLF00004661), [국토교통부 2026년 안내](https://www.korea.kr/news/policyFocusView.do?newsId=148968343&pkgId=49500808)
- 긴급복지는 초기 지원 요청과 이후 확인·조사 단계의 서류를 구분한다. 서초구의 6개월 거래내역 등은 관할 확인이 필요한 예시이며 전국 공통 필수 목록으로 일반화하지 않는다. 현장확인서는 이용자가 작성하는 서류로 넣지 않는다. 해당 페이지의 금액·소득 기준은 이번 서류 안내에 채택하지 않는다.
- 사용자 결정에 따라 서울형 주택바우처 일반바우처를 포함했다. `MANUAL-SEOUL-HOUSING-VOUCHER`는 말콩 내부 ID이며, 복지로 링크 칸은 공란으로 두고 공식 안내와 서식은 서울주거포털에 연결했다. [서울주거포털 일반바우처](https://housing.seoul.go.kr/site/main/content/sh_061010)

### 비통화 채널 공식 근거 (T10-7)

- 1366: [채팅 진입·유의사항](https://www.women1366.kr/?menuno=229), [사이트맵의 채팅 24시간 표시](https://www.women1366.kr/?menuno=235), [성평등가족부 사이버상담 운영 안내](https://www.mogef.go.kr/cc/wcc/cc_wcc_f002.do). 전화 운영시간을 채팅에 전용하지 않고 웹 채팅 자체의 안내로 확인했다. 이름·휴대전화번호를 익명으로 적을 수 있으나 지속 지원에 제한이 있을 수 있고, IP·상담내용 처리 및 상담기록 저장 안내가 있다. 비밀보장 예외도 있어 완전 익명·무기록을 보장하지 않는다.
- 112: [경찰청 112 신고방법(2025-06-13)](https://www.police.go.kr/user/bbs/BD_selectBbs.do?q_bbsCode=1007&q_bbscttSn=20250613093203002). 말할 수 없는 상황에서 112로 장소·상황·특징을 문자로 보내는 절차다(카드 2·3). 먼저 전화를 걸고 숫자 버튼을 누르는 ‘말 없는 112’ 절차와 구분한다. 익명성·응답 소요시간은 보장하지 않는다. 실제 신고·상담 접속은 수행하지 않았다.
- 채널 표 열은 명세의 `nonphone_channels` 필드를 유지하고 `anonymous,author,reviewer`를 보완한다. 카카오톡 채널은 수록하지 않는다.

### 작업·검증 현황 (확정 전 초안)

| 작업 | 상태 | 남은 확인 |
|---|---|---|
| T10-1 | 기존 10열 유지 + 6열 추가, 기존 20행 보존, 바우처 포함 및 내부 ID 확정 | — |
| T10-2 | 상세 미수집 확인 및 항목별 공식 근거 연결 완료 | — |
| T10-3 | 주거급여 1행 작성 완료 | 시연 내용 |
| T10-4 | 청년월세 1행 작성, 2026년 신규 접수 종료 및 다음 공고 확인 표시 | — |
| T10-5 | 긴급복지 기존 1행 보완 완료 | — |
| T10-6 | 서울형 일반바우처 1행 작성, 승인된 내부 ID 적용 | — |
| T10-7 | 1366 웹 채팅·112 문자 2행 작성 완료 | — |
| T10-8 | CSV 구조 검사 완료, 김윤지 공식 원문 대조·검수자 기록 완료(#32) | PR 1명 리뷰 |

현재 `manual/bokjiro_details.csv`는 16열·23행이며 서류 안내를 채운 서비스는 4개다. 기존 긴급복지 행을 보완하고 주거급여·청년월세·서울형 일반바우처를 추가했다. `manual/contact_channels.csv`는 11열·2행이다. UTF-8 BOM, 열 수, ID 고유성, 대상 필수값, 기존 비대상 19행 보존을 검사했다. 서류 안내 4행과 채널 2행은 공식 원문 대조를 마치고 검수자를 기록했다(#32). 서울형 바우처의 차상위계층 확인서·무보증월세 예외, 청년월세 담당 부처, 112 문자신고 출처와 적을 내용을 대조 결과에 맞춰 고쳤다.

`manual/doc_items.csv`(#66, 2026-12-19)는 위 4개 서비스의 `구비서류`·`작성서류`·`신청경로`·`발급링크` 문장을 서류 하나 = 한 행(9열·36행, UTF-8 BOM)으로 나눈 표다. 원문에 없는 내용은 더하지 않았고 각 행의 `source_url`은 원문 `출처URL` 중 하나다. 작성자는 AI 초안이며, 팀 결정으로 따로 검수하지 않아 검수자 칸이 없다. 파이프라인은 이 표를 `doc_guide`, `contact_channels.csv`를 `nonphone_channels`로 적재한다.

기존 주소 캐시로 SQLite를 재생성해 서비스 562건과 수작업 바우처 ID를 확인했다. 정제 파이프라인 pytest 25개가 통과했고, 기관·좌표·지오코딩 실패 목록은 기존 정제 결과와 일치했다. 공식 원문 대조는 #32에서 마쳤다.

### 조건표 출처 (#43)

`data/kg/support_conditions.csv`의 중앙부처 14개 서비스 조건은 2026-12-19 수집한 상세(`detail.tgtrDtlCn` 지원대상, `slctCritCn` 선정기준, `alwServCn` 지원내용)에서 옮겼다. `MANUAL-SEOUL-HOUSING-VOUCHER`는 [서울주거포털 일반바우처](https://housing.seoul.go.kr/site/main/content/sh_061010)의 지원대상·지원제외자·유의사항(2026년도 기준 중위소득)에서 옮겼다. 상세 필드는 아직 `services.target`·`criteria`에 적재하지 않는다(파이프라인 후속 작업).

## #67 주민센터와 기관 주소 확인 (2026-12-19)

| 파일 | 확인 대상 | 출처 |
|---|---|---|
| `manual/seoul_community_centers_manual.csv` | 서울 23개 구의 검색 누락 동 85곳 | 구청의 주민센터 청사·위치 안내와 민원 연락처. 안내 페이지가 나뉘면 같은 동 공식 홈페이지의 대표전화 또는 민원 연락처도 대조 |
| `manual/place_address_overrides.csv` | 경찰 관서 5곳, 허용된 생계·주거 복지시설 8곳 | 관할 경찰서, 구청, 시설 운영기관의 공식 안내. 대상 ID, 보정 주소, 확인 근거를 행별로 기록 |

두 표에 공식 URL과 실제 확인일을 기록했다. 독립 인원 검수는 GitHub PR에서 진행한다. 쉼터·보호시설은 제외했다. 정부 발행 원본 파일은 읽기 전용으로 유지했다.
