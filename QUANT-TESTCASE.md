# QUANT-TESTCASE — 퀀트 연구 묶음으로 하네스 읽기

> 2026-12 실제 진행 중인 퀀트 연구 7개 대상(국내 거래소 간 차익·lead-lag·maker 헤지, 무기한 선물 청산 전략 재검증)을 상태 전이에 대입한 **공개용 축약본**이다. 거래소명·손익·수수료 조건·로컬 경로는 공개하지 않으며, 상세본은 소유자가 로컬에 보관한다. 이 저장소에서 전략을 다시 실행하지 않았고, 실주문·API 키·유료 데이터는 쓰지 않는다.

```sh
python3 -m unittest discover -s tests -v
python3 -m harness.replay cases/quant-pilot.json
```

## 1. 조직 (원본 1: Coordination Board)

| 역할 | 하는 일 |
|---|---|
| Primary | 통합·조율, 상태 전이 기록, 사용자 보고 |
| W1-capture | 공개 호가 수집. 다른 역할은 봉인된 세그먼트만 읽음 |
| W2-arb | 거래소 간 차익 엔진 (Rust) |
| W3-leadlag | lead-lag 엔진 (Rust) |
| W4-verify | 독립 검증: 2회 실행 일치, DuckDB 대사, 앞 절반에서 파라미터 선택·뒤 절반 평가, 무작위 대조군 |
| W5-publish | 인계 문서·연구 레지스트리·지식 노트 갱신 |

DOPPLERGEIST에서 가져온 것: 역할·범위·커밋을 첫 줄에 쓰기, 의존성은 게이트(수집이 끝나기 전 중간 결과로 채택 금지), 실제 producer 기준 계약 검사, 작업자 생성·권한 변경은 사용자만, 증빙은 "이 수치가 재현되는가"에 답하는 것만. 버린 것: 10분 폴링, 모든 파일 해시.

실제 사례: lead-lag 엔진은 단위 테스트를 통과했지만 실데이터에서 청산 실패 복구 경로가 처리되지 않아 실패 수백 건이 쌓였다. DOPPLERGEIST에서 픽스처만 성공 판정에 도달하던 계약 불일치와 같은 유형이다.

## 2. 규칙 (원본 2) → 상태 전이

```mermaid
stateDiagram-v2
  [*] --> proposed
  proposed --> eligible: 이전 실험·중복 확인 기록
  eligible --> claimed: 역할명 + 범위 (lease 1개)
  claimed --> exploring
  exploring --> candidate
  exploring --> parked: 막힘·재실행 필요
  exploring --> rejected: 이유 기록
  parked --> claimed: 새 범위로 재착수
  candidate --> reviewed: 작성자와 다른 역할의 리뷰
  reviewed --> verified: 모든 체크 pass (queued·unrun ≠ PASS)
  verified --> published: 범위·한계 명시
  published --> withdrawn: 재감사 근거
```

| 수학 규칙 | 퀀트 해석 |
|---|---|
| 적격성 게이트 | 연구 RAG에서 이전 실패를 찾고 기록. 이미 탈락한 신호의 파라미터 변형은 새 대상이 아님 |
| 중복 게이트 | 거래소·다리 순서·진입/청산 규칙·수수료가 같으면 이름이 달라도 같은 대상 |
| 의의 우선 | 거래 수가 아니라 비용 차감 후 OOS 순손익과 강건성 |
| 출판 체인 | 후보 → 독립 리뷰 → 검증 → 판정표 반영 → 레지스트리 등록. 끝내기 전 새 전략 claim 금지 |
| 미실행 ≠ PASS | OOS가 대기 중이면 채택 불가 |
| "Lean 없음" 정직 표기 | "0bp 가정·수수료 공지 미확인·표본 N건·실지연 미계측" 표기 |

## 3. 실행 기록 (원본 3) → 7개 대상의 현재 상태

| 대상 (공개 ID) | 상태 | 요지 | issue #111 대응 |
|---|---|---|---|
| `arb-replay-venueB-first` | rejected | 비용 차감 후 손실, 미해결 노출 | 경로 폐기 |
| `solo-lag` | rejected | 거래당 음수 | 경로 폐기 |
| `statarb-ewma60` | rejected | 낮은 임계값은 손실, 높은 임계값은 진입 거의 없음 | 경로 폐기 |
| `leadlag-faq-60s` | parked | 버그 수정 후에도 전 조합 손실. 전체 표본 재실행 전이라 확정 보류 | 첫 경로 parked |
| `maker-taker-hedge` | parked | 재고 재충전 가정에선 이익, 연속 운용 시 재고 소진. 이체 비용 확인이 차단 요인 | 차단 요인 기록 |
| `premium-reversion-btc` | **candidate** | 소표본 양수, 지연에 민감 | 반례 후보 |
| `liquidation-fade-e1` | withdrawn | 원 표본이 데이터 공급자 행 수 한도에서 잘림. 전체 표본에선 우위 없음 | 11/29 선행 해결 감사와 같은 철회 |

재생 중 게이트가 **거부한** 5건:

1. 같은 명세의 후보를 다른 이름으로 다시 제안 → `duplicate exact target`
2. 진행 중 후보를 다른 역할이 병렬 claim → `active claim`
3. 작성자가 자기 결과를 리뷰 → `reviewer must be independent`
4. 리뷰 없이 소표본 결과 채택 → `no accepting independent review`
5. OOS `queued`·2회 실행 `unrun` 상태로 검증 통과 처리 → `not passed`

마지막 활동 후 4시간이 지나면 후보의 lease가 자동 해제된다(issue #111의 stale claim 규칙). 해제는 결과 철회가 아니다.

## 4. 후보를 끝까지 보내는 절차

1. 전체 수집 종료 후 새 범위 게시: 파라미터는 앞 절반에서 고르고 뒤 절반에서 평가, 수수료 기준과 민감도 명시.
2. 같은 입력 2회 실행 결과가 같은지 확인.
3. 다른 역할이 리뷰: 진입가 lookahead, 한쪽 체결 실패, 재고·현금 회계, 지연 가정.
4. 검증: OOS pass, DuckDB 대사, 무작위 진입 대조군.
5. 출판: 판정표 갱신 + 범위·한계 표기. 표본이 여전히 작으면 published가 아니라 parked("표본 부족")가 정직한 상태.
6. 남은 의무(추가 수집, 실측 지연, 수수료 공지 확인)는 별도 대상으로 분리.

실거래 전환은 이 하네스 범위 밖이다. 사용자 승인과 별도 리스크 검토가 필요하다.

## 5. 한계

- 상태·게이트의 일관성만 검사한다. 전략 성과나 하네스의 성능 개선을 증명하지 않는다.
- 시각은 문서 날짜 기준 근사치다.
- `liquidation-fade-e1`의 published 단계는 하네스 도입 전 원 연구 결과를 모델링한 것이며, 당시 실제 리뷰 절차는 확인하지 않았다.
- 이 저장소의 Python은 연구 운영 도구다. 전략 로직은 Rust + DuckDB에 있다.
