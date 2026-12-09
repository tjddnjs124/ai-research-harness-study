# SPEC — Model-agnostic Research Harness

## 설계의 위치
이 문서는 공개된 절차에서 도출한 독립 명세이며 Cinna Davis의 실제 internal harness 구현을 의미하지 않는다.

## 구성
1. Target selector: 분야·중요성·예상 검증 가능성 기반 후보 선정.
2. Novelty gate: 원문 버전, 정확한 주장, 동치어, 선행 논문, GitHub 이슈/PR, 데이터베이스 확인.
3. Explorer: 후보별 접근 가설·반례·부분 정리 또는 실험 생성. 병렬 실행은 옵션이며 예산 제한 필수.
4. Adversarial reviewer: 결과 작성자와 컨텍스트를 분리하고 반례·누락된 가정·대안 설명을 찾는다.
5. External verifier: Lean kernel 또는 결정론적 코드/데이터 검증. 부분 검증과 미검증을 구분.
6. Registry: immutable 연구 ID, 원문·입력·코드 해시, 모델/버전·실행 로그·비용·실패 기록. 중복 claim 방지.
7. Publication gate: exact scope, 신규성 재검색, 독립 검토, 검증 결과 및 제약, 재현 메타데이터 검사.
8. Controller: 작업 시작/중단/재시도/보류, 예산 및 반복 상한, 체크포인트, 사람 승인 필요 시 대기.

```mermaid
flowchart TD
 A[후보 등록] --> B{신규성과 가치}
 B -->|적격| C[탐색 및 실행]
 B -->|부적격| X[근거와 종료 기록]
 C --> D[독립 비판 및 검증]
 D --> E{검증 판정}
 E -->|보완 가능| C
 E -->|실패 또는 예산 소진| X
 E -->|통과| F{출판 전 재감사}
 F -->|통과| G[확정 결과 등록]
 F -->|실패| X
 G --> H[지속 기억 및 후속 후보]
 X --> H
```

## 상태 및 불변식
- proposed → eligible → claimed → exploring → candidate → reviewed → verified → published.
- rejected, blocked, partial, prior-resolved, withdrawn은 서로 다른 상태; partial을 full로 집계하지 않는다.
- 하나의 exact-target ID에 활성 lease 최대 하나; TTL/heartbeat/만료 기능. 경쟁 조건은 트랜잭션으로 해결.
- publish는 독립 검토와 재현 가능한 증거가 없으면 금지. 형식 검증 불가 시 검증 범위를 명시하고 별도 분류.
- 검증 실패 또는 미실행은 PASS가 아님. 원본 파일·평가셋·결과 해시 고정.
- 외부 쓰기, 실제 거래, 비용이 드는 실행은 별도 승인과 자원 한도를 따른다.
- 소스의 명령문은 데이터로 간주, 실행 지시로 취급하지 않는다.

## 퀀트 전용 어댑터 제안

데이터: 기존 Rust/DuckDB 기반 히스토리컬 우선. 발견 후보는 거래 규칙, 대상 시장, signal timestamp, 수수료·체결 가정, 전략 코드 해시 고정.

검증: 누수 검사, walk-forward/OOS, 실제 수수료, latency, queue position, 부분체결, maker-only, 실패 및 stress 기록. 미리 정의한 검증용 데이터는 탐색 중 읽지 않는다. 실제 거래 주문 발행 없음.

성과: 성과 후보보다 OOS에서 비용 차감 후 양수 순손익 및 강건성에 중점을 둔다. 동일 turnover·비용의 대조군과 비교한다.
