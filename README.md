# AI Research Harness Study (Cinna Davis)

## [가설 등록 및 워커 비교 실행하기](docs/workers.md)

가설별 담당 등록, 하위 실험·실패 이력, 첫 댓글 인계, 예측과 체결 판정 분리, 동일 예산의 단일·병렬 비교를 지원한다. [6회 합성 실험](evidence/worker-trials.json)에서는 검증 대기가 늘어 확대를 보류했다.

## 2026-12-12 · [지속형 워커 심층 조사 전체 목차](study/README.md)

Cinna Davis가 발표한 60개 워커와 워커당 하위 에이전트 10개의 공개 작업 기록을 추적했다. 실제 동시 실행 수와 비용은 확인되지 않았다.

- [작업량](study/analysis/03-measurement.md) · 게시 후 6시간 이슈 171건과 PR 151건. 조사 시점 main 순위표 206건.
- [출판 병목](study/analysis/04-integration.md) · 원고 19편의 공통 수정 경로와 282건 통합 후보를 대조했다. 후보는 조회 당시 미병합이다.
- [실행 증거](study/evidence/reproduction.md) · 원본 유한 계산 두 건 재실행, 목록 3개 비교, 공개 메타데이터와 오프라인 테스트.
- [12월 12일 첫 분석](docs/04-persistent-workers-2026-12-12.md) · [실무 적용 양식](study/operations/worksheet.md)

## 이전 조사 기록 · 2026-12-10

> 2026-12-10 KST 기준 독립 연구 보고서. Cinna Davis의 공개 연구 운영 방식을 분석하고 모델 독립적인 연구 하네스로 재구성한다. 원저자의 비공개 시스템을 복제하거나 공식 소스라고 주장하지 않는다.

## 핵심 결과

- 원본 README의 Results 표 202개: Lean 완전 검증 81, 계산 증명 포함 부분 검증 8, 부분 검증 26, Lean 미검증 87.
- 2026-11-29 신규성 감사: 198개 중 8개(4.04%) 선행 해결을 발견해 순위 제외. 이 비율은 당시 표의 감사 결과이며 현재 오류율의 추정치가 아니다.
- 비공개 특화 하네스, 수개월 시행착오, 야간 장시간 연구는 본인 게시물에 근거한다. 정확한 에이전트 수·모델 라우팅·비용·소스·전체 프롬프트는 알려지지 않았다.
- 최신 공개 운영 규칙은 문제 발굴 → 신규성 확인 → 탐색 → 독립 리뷰 → 재현 검증 → 승인된 출판 → 재감사로 이어진다.
- 본인 홈페이지 기준 2027년 여름 Neuralink 소프트웨어 인턴 예정. 수학 연구가 채용의 직접 원인이었다는 근거는 없다.

## 2026-12-10 추가 학습: 구축 → 규칙 → 실행

| # | 원본 | 역할 | 정리 |
|---|---|---|---|
| 1 | [DOPPLERGEIST Discussion #39](https://github.com/1337isnot1337/DOPPLERGEIST/discussions/39) | AI 에이전트 조직 구축·조율 (Primary + W0~W5) | [docs/01-coordination-board.md](docs/01-coordination-board.md) |
| 2 | [solved-conjectures AGENTS.md](https://github.com/1337isnot1337/solved-conjectures/blob/main/AGENTS.md) | 연구 운영 규칙 (적격성·중복·출판 체인·대사) | [docs/02-research-rules.md](docs/02-research-rules.md) |
| 3 | [solved-conjectures issue #111](https://github.com/1337isnot1337/solved-conjectures/issues/111) | 실행 사례 (탐색 → 실패 → 해제 → 재착수 → 반례 → 검증) | [docs/03-execution-case.md](docs/03-execution-case.md) |

- 보드 #39: 게시물 2,288개 중 94.6%가 11/3~11/4 이틀에 집중, 한 계정을 공유해 역할명으로 구분. 이후 소유자가 증빙 문서 축소·합성 데이터 금지·하위 에이전트 생성 금지를 직접 지시했다.
- 규칙: 실행 안 된 체크는 PASS가 아니고, 후보 → 리뷰 → 출판 → 이슈 종료 체인을 끝내기 전 새 claim 금지.
- #111: 첫 경로를 불가능 증명서로 닫고, 4시간 stale 규칙으로 claim 해제 후 재착수해 반례를 냈다. 출판 시 "심사 전·Lean 없음"을 명시했고 Lean 완전 검증은 이후 추가됐다.
- 세 원본을 [harness/lifecycle.py](harness/lifecycle.py) 상태 전이 게이트로 구현하고, 실제 퀀트 연구 7개 대상으로 [QUANT-TESTCASE.md](QUANT-TESTCASE.md)에서 재생했다.

## 읽는 순서

| 파일 | 내용 |
|---|---|
| [REPORT.md](REPORT.md) | 사실 검증 및 최신 변경, 정량 집계 |
| [SPEC.md](SPEC.md) | 재구성한 하네스 명세 및 상태 전이 |
| [PLAN.md](PLAN.md) | 모델 독립 구현·실험 계획 |
| [TASKS.md](TASKS.md) | 체크포인트와 실증 합격 기준 |
| [EVIDENCE.md](EVIDENCE.md) | 출처·고정 커밋·근거 수준 |
| [CHECKPOINT.md](CHECKPOINT.md) | 조사 완료 범위, 미검증 사항 |
| [docs/](docs/) | 원본 1·2·3 학습 노트 |
| [QUANT-TESTCASE.md](QUANT-TESTCASE.md) | 퀀트 연구로 하네스 설명 (공개용 축약본) |
| [harness/lifecycle.py](harness/lifecycle.py) | 상태 전이·claim lease·리뷰·검증·출판 게이트 |
| [cases/quant-pilot.json](cases/quant-pilot.json) | 퀀트 7개 대상 재생 케이스 |
| [scripts/analyze_board.py](scripts/analyze_board.py) | 보드 export 집계 도구 |
| [evidence/board-39-stats.json](evidence/board-39-stats.json) | 보드 #39 집계 결과 |
| [scripts/count_catalogue.py](scripts/count_catalogue.py) | 원본 README 상태 집계 도구 |
| [evidence/catalogue.json](evidence/catalogue.json) | 고정 스냅샷 집계 |

## 재현

Python 3 표준 라이브러리만 필요하다.

```sh
python3 -m unittest discover -s tests -v
# GitHub CLI로 고정된 원본 README를 내려받을 수 있다면:
gh api 'repos/1337isnot1337/solved-conjectures/contents/README.md?ref=c413381fe43ac9856be7bc2033d170a82df9c7de' -H 'Accept: application/vnd.github.raw+json' > /tmp/cinna-readme.md
git hash-object /tmp/cinna-readme.md
python3 scripts/count_catalogue.py /tmp/cinna-readme.md
```

원본 README blob SHA: `a9ff4d4c0e1c99308069d8ca5cdc22ff75751f29`.

보드 집계 재현(답글이 한 댓글에 100개를 넘으면 스크립트가 불완전 export로 거부한다):

```sh
python3 -m harness.replay cases/quant-pilot.json
# 보드 export: 최상위 댓글을 GraphQL로 페이지 순회(replies first:100)해 JSON 배열로 저장한 뒤
python3 scripts/analyze_board.py board39.json
```

## 범위

연구 보고서, 재현용 통계 도구, 상태 전이 게이트의 최소 구현과 테스트가 완성 산출물이다. 자율 하네스의 성능 개선, 전략 수익, 수학적 증명 검증을 완료했다는 주장이 아니다.

Credit: [Cinna Davis](https://itsdavis.com/), [solved-conjectures](https://github.com/1337isnot1337/solved-conjectures), GPT-6.2 Astra 및 원본 프로젝트에 결과별로 명시된 기여자.
