# AI Research Harness Study (Cinna Davis)

> 2026-12-10 KST 기준 독립 연구 보고서. Cinna Davis의 공개 연구 운영 방식을 분석하고 모델 독립적인 연구 하네스로 재구성한다. 원저자의 비공개 시스템을 복제하거나 공식 소스라고 주장하지 않는다.

## 핵심 결과

- 원본 README의 Results 표 202개: Lean 완전 검증 81, 계산 증명 포함 부분 검증 8, 부분 검증 26, Lean 미검증 87.
- 2026-11-29 신규성 감사: 198개 중 8개(4.04%) 선행 해결을 발견해 순위 제외. 이 비율은 당시 표의 감사 결과이며 현재 오류율의 추정치가 아니다.
- 비공개 특화 하네스, 수개월 시행착오, 야간 장시간 연구는 본인 게시물에 근거한다. 정확한 에이전트 수·모델 라우팅·비용·소스·전체 프롬프트는 알려지지 않았다.
- 최신 공개 운영 규칙은 문제 발굴 → 신규성 확인 → 탐색 → 독립 리뷰 → 재현 검증 → 승인된 출판 → 재감사로 이어진다.
- 본인 홈페이지 기준 2027년 여름 Neuralink 소프트웨어 인턴 예정. 수학 연구가 채용의 직접 원인이었다는 근거는 없다.

## 읽는 순서

| 파일 | 내용 |
|---|---|
| [REPORT.md](REPORT.md) | 사실 검증 및 최신 변경, 정량 집계 |
| [SPEC.md](SPEC.md) | 재구성한 하네스 명세 및 상태 전이 |
| [PLAN.md](PLAN.md) | 모델 독립 구현·실험 계획 |
| [TASKS.md](TASKS.md) | 체크포인트와 실증 합격 기준 |
| [EVIDENCE.md](EVIDENCE.md) | 출처·고정 커밋·근거 수준 |
| [CHECKPOINT.md](CHECKPOINT.md) | 조사 완료 범위, 미검증 사항 |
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

## 범위

연구 보고서와 재현용 통계 도구가 완성 산출물이며, 자율 하네스 자체의 신규 구현·실험 또는 수학적 증명 검증을 완료했다는 주장이 아니다.

Credit: [Cinna Davis](https://itsdavis.com/), [solved-conjectures](https://github.com/1337isnot1337/solved-conjectures), GPT-6.2 Astra 및 원본 프로젝트에 결과별로 명시된 기여자.
