# 07 · 병합된 두 원고와 승계된 PR

[목차](../README.md) · [원시 시각](../evidence/events.csv) · [병합 메타데이터](../evidence/manuscripts.csv)

## 생성에서 이슈 종료까지

| 단계 · 12월 12일 KST | #917의 9색 경우 | #584의 강한 6-사이클 조건 |
|---|---|---|
| 담당 이슈 | [#1372](https://github.com/1337isnot1337/solved-conjectures/issues/1372) 05:09:40 | [#1347](https://github.com/1337isnot1337/solved-conjectures/issues/1347) 04:46:01 |
| PR 생성 | [#1386](https://github.com/1337isnot1337/solved-conjectures/pull/1386) 05:19:39 | [#1389](https://github.com/1337isnot1337/solved-conjectures/pull/1389) 05:23:23 |
| 병합 | 05:32:05 | 06:11:40 |
| 이슈 종료 | 05:32:07 | 06:11:41 |
| PR 생성→병합 | 12분 26초 | 48분 17초 |
| 이슈 생성→종료 | 22분 27초 | 1시간 25분 40초 |

PR 이전의 탐색과 준비 시간을 포함하는지 확인할 수 없으므로 이 수치를 모델의 추론 시간으로 해석하지 않는다. 특히 #1347은 X 발표 전 14분 17초에 이미 열렸다.

### #917에서 왜 9색을 따로 명시했는가

[출처와 검토](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-917-critical-graphs/REVIEW.md)는 일반 공식에 기존 반례가 있었다고 기록한다. 새 결과의 초점은 9색에서 예상된 계수 1/3에 대해 2/5 이상의 하한을 제시한 것이다. [유한 검사](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-917-critical-graphs/verify.py)는 네 구성에서 교차 간선의 양방향을 모두 확인한다. 각 증인 색칠이 모든 정점을 덮고 목표 간선에서만 충돌하는지 확인한다. 전체 점근 논증과 수학적 우선권은 이 검사에 포함되지 않는다.

### #584에서 왜 같은 번호로 PR이 두 개인가

[#1389](https://github.com/1337isnot1337/solved-conjectures/pull/1389)는 강한 연결성에서 제안된 지수를 다룬다. [#1439](https://github.com/1337isnot1337/solved-conjectures/pull/1439)는 보통 연결성과 강한 연결성의 경계에 관련된 별도 질문을 다룬다. 원 문제 번호만으로 중복 여부를 판단하면 두 후보가 섞인다. [자체 점검](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-584-strong-c6/audit.md)은 작은 예제가 확률 추정과 큰 그래프 구성을 증명하지 않는다고 밝힌다.

### #361에서 닫힌 PR이 실패로 집계될 뻔한 이유

[#1393](https://github.com/1337isnot1337/solved-conjectures/pull/1393)은 병합 없이 닫혔다. [#1466](https://github.com/1337isnot1337/solved-conjectures/pull/1466)은 앞선 작업을 보존했다고 밝히며 #1369와 #1412를 함께 닫았다. main에 [홀수 목표](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-361/README.md)와 [정수 경계](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-361-critical/README.md)가 별개 항목으로 남았다. PR 단위로만 계산하면 첫 PR의 기여를 잃고 두 번째 PR의 결과 수도 과소평가한다.

## 실무적으로 추적할 관계

이슈와 결과는 다대다 관계다. 각 기록에 `issue → claim scope → research commit → source PR → integration PR → main path` 연결을 둔다. 승계된 작업에는 원 PR과 후속 PR을 모두 남기고 최종 성과는 정확한 명제 단위로 한 번만 계산한다.
