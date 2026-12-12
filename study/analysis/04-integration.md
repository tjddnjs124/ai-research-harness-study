# 04 · 개별 연구가 한 출판 PR에 모인 이유

[목차](../README.md) · [19개 PR 원장](../evidence/manuscripts.csv) · [파일 경로](../evidence/paths.json) · [통합 경로](../evidence/integration.json)

## 연구 폴더는 분리돼도 색인은 공유한다

12월 11일 원고 색인의 19개 PR은 모두 main을 대상으로 했다. 한 PR이 수정한 파일 수는 최소 11, 중앙값 13, 최대 17이다. 254건의 파일 변경을 경로로 중복 제거하면 120개가 남는다. 다음 8개 경로만 둘 이상의 PR에 등장했다.

| 변경 파일 | 19개 중 등장 횟수 | 공유하는 이유 |
|---|---:|---|
| `README.md` | 19 | 순위·표시 기호 |
| `CONTENTS.md` | 19 | 상세 탐색 목록 |
| `HISTORY.md` | 19 | 연구 이력 |
| `docs/lean-status.md` | 19 | 검증 수준 |
| `docs/verification.md` | 19 | 재현 명령 |
| `scripts/build_site.py` | 19 | 사이트 상태 분류와 생성 |
| `.github/workflows/verify.yml` | 18 | 결과별 계산 |
| `site/search-aliases.json` | 10 | 검색 별칭 |

공유 8개 경로의 수정 횟수는 142/254건으로 55.9%다. 매 PR이 앞의 6개를 건드렸으므로 가능한 PR 쌍 171개가 전부 파일 수준에서 겹친다. 같은 파일 안에서 수정한 줄이 다르면 병합할 수 있다. 실제 충돌 수나 충돌 해결 시간은 이 수치에서 알 수 없다.

## 통합 PR #1695를 역추적한 결과

[PR #1695](https://github.com/1337isnot1337/solved-conjectures/pull/1695)는 12월 12일 12:33:47 KST에 열렸다. 6시간 이벤트 창 이후다. 작성자는 63개 출판 PR의 작업을 모아 76개 순위 항목을 추가했다고 기록했다. 여기에는 기존 부분 결과에서 올라온 #611도 포함된다. [고정된 이력](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/docs/history-2026-12-11-12.md)과 [후보 목록](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/README.md)을 함께 읽어야 한다.

1. 기존 19편 중 2편은 이미 main에 병합됐다.
2. 나머지 17편에서 `results/` 경로만 뽑으면 고유 파일 102개다.
3. 통합 PR의 변경 파일 537개에 102개 경로가 모두 있다. 이 통합안에서 이미 병합된 두 PR의 결과 경로 10개는 변경 목록에 없었다.
4. 조회 당시 통합 PR은 열려 있었다. 후보를 반영한 282개와 main의 206개를 별도로 표기한다.

**경로 일치와 내용 일치의 차이**를 확인하기 위해 PR 본문에서 수정이 언급된 네 묶음에서 파일을 하나씩 골랐다. [Git blob 대조](../evidence/blob-sample.csv)에서 3개가 달랐다. 의도적으로 수정 사례를 골랐으므로 이 비율을 102개 전체로 확대하지 않는다.

| 원 PR | 표본 | 대조 결과 |
|---|---|---|
| [#1501](https://github.com/1337isnot1337/solved-conjectures/pull/1501) | [소개 파일](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/results/erdos-676-square-density/README.md) | 폭이 정수라는 조건 추가 |
| [#1420](https://github.com/1337isnot1337/solved-conjectures/pull/1420) | [SPECTRUM.md](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/results/hhp-gap-monotonicity/SPECTRUM.md) | 누락 집합을 다루는 논증 수정 |
| [#1504](https://github.com/1337isnot1337/solved-conjectures/pull/1504) | [proof.md](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/results/jeffries-hypertournaments/proof.md) | 나머지 인덱스 구성 변경 |
| [#1519](https://github.com/1337isnot1337/solved-conjectures/pull/1519) | [embedding.md](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/results/ulam-triple-decompositions/embedding.md) | 해당 표본의 blob 동일. 다른 파일까지 동일하다는 뜻은 아님 |

## 왜 이 구성이 중요한가

평소 지침은 주제별 출판을 선호한다. 이번 통합안은 공통 목록의 충돌을 정리하기 위해 여러 출판 후보를 골라 모았다. research 전체를 main에 병합하는 접근과는 범위가 다르다. [조율 댓글](https://github.com/1337isnot1337/solved-conjectures/issues/156#issuecomment-7647304457)은 별도 통합 담당자가 공유 PR을 맡고 원 작업자는 병합 파일 확인과 이슈 종료를 계속 책임진다고 기록한다.

우리 시스템에 적용한다면 각 연구자가 결과 폴더와 검증 목록을 제출하고, 공통 색인은 하나의 생성기로 만들도록 설계한다. 승인 단위는 `원본 PR → 원본 커밋 → 통합 커밋 → 결과 경로 → 재검사 결과`다. 통합 과정에서 증명·식·코드가 바뀌면 해당 조건에 대한 검사를 다시 실행한다.
