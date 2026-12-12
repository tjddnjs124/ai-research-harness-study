# 03 · 발표 시각을 기준으로 본 작업량

[목차](../README.md) · [이벤트 340행](../evidence/events.csv) · [닫힌 PR](../evidence/closed.csv) · [재계산 결과](../evidence/summary.json)

기준점은 [X 게시 시각](https://x.com/1337isnot1337/status/2131479205196316831) 2026-12-12 05:00:18 KST다. 워커를 이미 시작했다는 게시물이므로 실제 가동 시작 시각은 알 수 없다. 표의 끝 시각은 다음 구간에 포함한다.

| 12월 12일 KST 시작 | 다음 1시간 이슈 | PR | 합계 |
|---|---:|---:|---:|
| 03:00:18 | 0 | 0 | 0 |
| 04:00:18 | 16 | 2 | 18 |
| 05:00:18 | 54 | 32 | 86 |
| 06:00:18 | 49 | 49 | 98 |
| 07:00:18 | 19 | 23 | 42 |
| 08:00:18 | 22 | 19 | 41 |
| 09:00:18 | 18 | 13 | 31 |
| 10:00:18 | 9 | 15 | 24 |
| **게시 후 6시간** | **171** | **151** | **322** |

첫 두 시간에 이슈 103건과 PR 81건이 열렸다. 합산 184/322건으로 57.1%다. 뒤의 네 시간은 138건이다. 초반 집중은 관찰되지만 이후 감소가 모델 사용량 제한, 검토 대기, 작업 난이도 중 어느 요인 때문인지는 판별할 수 없다.

## 열린 PR과 실제 병합

게시 후 6시간에 생성된 151개 PR 중 조회 시점에 열린 것은 143개, 닫힌 것은 8개였다. 닫힌 8개를 개별 조회해 병합 시각이 있는 5개를 분리했다. 이 중 [#1545](https://github.com/1337isnot1337/solved-conjectures/pull/1545)는 관측 구간이 끝난 뒤 병합됐다. **구간 안에 생성되고 그 안에 병합도 끝난 PR은 4개**다.

| PR | 조회 시 판정 | 해석 |
|---|---|---|
| [#1386](https://github.com/1337isnot1337/solved-conjectures/pull/1386) | 병합 | Erdős #917의 9색 경우 |
| [#1389](https://github.com/1337isnot1337/solved-conjectures/pull/1389) | 병합 | Erdős #584의 강한 연결성 문제 |
| [#1393](https://github.com/1337isnot1337/solved-conjectures/pull/1393) | 미병합 종료 | #1466에서 작업 보존 |
| [#1449](https://github.com/1337isnot1337/solved-conjectures/pull/1449) | 병합 | 순위 밖 부분 정리 |
| [#1466](https://github.com/1337isnot1337/solved-conjectures/pull/1466) | 병합 | 이슈 두 개와 연결된 #361의 두 결과 |
| [#1520](https://github.com/1337isnot1337/solved-conjectures/pull/1520), [#1605](https://github.com/1337isnot1337/solved-conjectures/pull/1605) | 미병합 종료 | 상태만으로 수학적 기각 여부를 판단할 수 없음 |
| [#1545](https://github.com/1337isnot1337/solved-conjectures/pull/1545) | 병합 | 원고 색인 수정. 새 증명 19건의 병합으로 셀 수 없음 |

열린 PR은 관찰 종료 시점까지 기다린 기간이 서로 다른 **우측 검열 자료**다. 단순 병합 비율을 최종 성공 확률로 해석하면 늦게 생성된 작업이 불리해진다. 동일한 추적 기간을 적용하고 통합 승계·중복·철회·검토 대기를 구분해야 한다.

## 카탈로그를 개별 경로로 비교한 결과

| 고정본 | 완전 Lean | 계산 포함 부분 | 부분 | Lean 없음 | 합계 |
|---|---:|---:|---:|---:|---:|
| [기존 조사](https://github.com/1337isnot1337/solved-conjectures/blob/c413381fe43ac9856be7bc2033d170a82df9c7de/README.md) | 81 | 8 | 26 | 87 | 202 |
| [main](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/README.md) | 81 | 8 | 27 | 90 | 206 |
| [#1695 후보](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/README.md) | 81 | 8 | 27 | 166 | 282 |

이전 보고서의 순증만 보면 부분 검증 결과가 한 개 새로 생긴 것처럼 보인다. [경로별 대조](../evidence/catalogue.csv)에서는 새 결과 네 개가 모두 Lean 미검증이었고 기존 `feray-conjugate-power-word` 한 개가 미검증에서 부분 검증으로 이동했다. 새 경로는 `erdos-361`, `erdos-361-critical`, `erdos-584-strong-c6`, `erdos-917-critical-graphs`다.

후보는 기존 206개 상태를 유지하면서 76개를 더했다. 후보의 완전 검증 비중은 81/282로 28.7%이고 main은 81/206으로 39.3%다. 분모가 늘어난 효과다. 증명 품질이나 워커별 성과 변화로 해석할 수 없다. 순위는 중요도와 동점 규칙이 있으므로 마지막 순위 숫자로 건수를 세지 않았다.
