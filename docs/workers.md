# 가설 등록과 워커 처리량 실험

[원래 요구사항 5절](04-persistent-workers-2026-12-12.md) · [예시 가설](../cases/worker.json) · [실행 원본](../evidence/worker-run.json) · [6회 반복](../evidence/worker-trials.json)

## 결론

**현재 표본에서는 확대 보류.** 192개 합성 에피소드에서 1~12초 예측 구간을 비교했다. 각 실행은 고유 가설 12개와 의도적으로 중복한 요청 1개를 받았다. 각 조건은 탐색과 재현을 합쳐 24회로 제한했다. 탐색 1개와 3개 모두 별도 검증 프로세스 1개를 둔다. 6회에 걸쳐 선후 순서를 교대로 바꿨다.

| 반복별 지표의 중앙값 | 탐색 1개 | 탐색 3개 |
|---|---:|---:|
| 독립 구현과 일치한 고유 가설 | 12/12 | 12/12 |
| 초당 일치 가설 | 71.82 | 70.96 |
| 검증 시작 대기 중앙값 | 0.634 ms | 3.193 ms |
| 검증 시작 대기 p95 | 1.1085 ms | 7.7601 ms |
| 중복 요청 / 실제 중복 수행 | 1/13 · 0% | 1/13 · 0% |
| 일치 한 건당 연산 단위 | 2 | 2 |

작은 작업은 프로세스 생성과 통신 비용의 영향을 많이 받는다. 여기서 독립 재현은 같은 생성 입력을 대상으로 일괄 계산과 이벤트별 현금 원장이 일치한 경우다. 서로 다른 연구자나 LLM의 독립 심사를 받지 않았다. 연산 단위는 탐색 1회 또는 재현 1회다. 절대 비용이나 토큰 사용량은 측정하지 않았다. `--unit-price`에 동일 단위의 단가를 입력할 때만 가정 비용이 나온다. 보고서에는 단가 미지정으로 null을 유지했다. 설정된 예산이 모자라면 짝수 단위까지만 탐색과 검증을 함께 배정한다.

## 실행

저장소 루트에서 Python 3.10 이상, macOS 또는 Linux로 실행한다. 기본 원장은 일반 Git 체크아웃의 `.git/research-workers.json`이다. 다른 위치나 Git worktree라면 모든 명령에 같은 `--ledger` 경로를 지정한다. 외부 모델 호출·거래소 연결·주문은 없다.

```sh
python3 -m unittest discover -s tests -v
python3 -m harness.capacity --count 12 --workers 3 --budget 24
python3 -m harness.trials
python3 -m harness.workers claim --actor fixture-runner
python3 -m harness.register_run --actor fixture-runner --commit "$(git log -1 --format=%H -- evidence/worker-run.json)"
python3 -m harness.workers show
python3 -m harness.handoff
python3 -m harness.workers release --actor fixture-runner
```

`register_run`은 저장된 실행 보고서의 1초 가설을 새로 계산해 대조한 뒤 등록한다. 별도의 벤치마크를 반복해도 원래 보고서를 덮어쓰지 않는다. 커밋에는 인계에 연결할 모든 근거 파일이 있어야 한다. `show`는 전체 이력, `comment`는 최신 실험과 재개 정보만 표시한다. 같은 원장에서 매번 새 실험 번호를 부여한다.

## 실제 연구 입력

1. `cases/worker.json`을 복사한다. 거래쌍, 방향을 포함한 신호 정의, 양의 정수 예측 구간(ms), 체결 방식, 데이터 버전으로 SHA-256 식별자를 만든다. 같은 가설의 임계값·시드 등은 `params`에 둔다. 시세 데이터 버전에는 실제 데이터 해시를 사용하는 편이 좋다. 다른 문장으로 쓴 동치 가설은 사람이 확인한다.
2. `python3 -m harness.workers claim --spec my.json --actor W1`로 등록한다. 동일 호스트와 동일 원장 경로에서 파일 잠금과 원자적 교체로 경쟁 등록을 막는다. `touch`와 `record`는 기존 하네스의 4시간 기준을 갱신한다. 만료 뒤 다른 담당자가 재등록할 수 있다. 별도 호스트 간 분산 잠금은 지원하지 않는다.
3. `python3 -m harness.workers record --spec my.json --actor W1 --input run.json`으로 아래 항목을 제출한다. 예시는 형식 설명용이며 실제 파일 경로와 40자리 Git SHA를 넣어야 한다.

```json
{
  "params": {"threshold": 2},
  "command": "python3 -m harness.capacity",
  "commit": "<40자리 소문자 Git SHA>",
  "evidence": ["evidence/worker-run.json"],
  "prediction": "fail",
  "execution": "pending",
  "reason": "대조군을 이기지 못한 조건을 기록",
  "unresolved": "수신 시각 편향",
  "next_action": "검증 기간 재생"
}
```

4. 예측은 pass 또는 fail, 체결은 pass·fail·pending이다. fail이면 실패 조건과 재현 명령을 남긴다. 체결 pass는 `checks` 안의 `latency, queue, partial_fill, fees, flat_inventory`가 모두 true이고 `net_pnl`이 유한한 양수일 때만 기록된다. 일반 record는 제출자의 보고를 형식 검증한다. 실거래 원장을 자동 감사하는 기능은 없다.
5. `python3 -m harness.workers review --spec my.json --actor W2 --input review.json`을 사용한다. 입력 예시는 `{"run":1,"verdict":"pass","receipt":"검토 근거 경로 또는 커밋"}`이다. 현재 담당자와 작성자의 자기 검토, 이전 실험 승인을 거절한다. 새 실험은 review와 publication을 pending으로 초기화한다. 역할명은 본인 인증이 아니다. 기존 [출판 절차](../harness/lifecycle.py)를 대체하거나 자동 승인하지 않는다.

## 예시 이슈에서 재개하기

[이슈 #1 인계 댓글](https://github.com/tjddnjs124/ai-research-harness-study/issues/1#issuecomment-7648572121)에 해당하는 [합성 실험 원장](../evidence/worker-checkpoint.json)은 담당 해제 직후의 초기 스냅샷이다. 새 경로로 복사하여 아래와 같이 확인한다. 이미 작업 중인 최신 원장에 덮어쓰지 않는다. 이후 GitHub 댓글 버전이 더 높으면 최신 원장을 확보한 뒤 계속한다.

```sh
d=$(mktemp -d)
cp evidence/worker-checkpoint.json "$d/ledger.json"
python3 -m harness.handoff --ledger "$d/ledger.json"
python3 -m harness.workers claim --ledger "$d/ledger.json" --actor W2
```

실데이터로 바꾸면 가설 ID도 바뀌므로 별도의 이슈로 관리한다.

## GitHub 첫 댓글

`python3 -m harness.handoff --spec my.json`은 미리보기다. 첫 줄의 HTML 식별자를 이 저장소의 해당 이슈 본문에 넣어 연결한다. 인증된 GitHub CLI에서 `python3 -m harness.handoff --spec my.json --sync 이슈번호`를 실행하면 첫 댓글이 없을 때 생성하고, 동일 식별자의 첫 댓글은 갱신한다. 같은 내용은 쓰지 않는다. 관련 없는 댓글·더 오래된 로컬 버전은 거절한다. 마지막에 GitHub에서 다시 읽어 확인한다.

한 이슈는 하나의 원장과 동기화 담당자 하나를 사용한다. 첫 댓글에서 원장 전체를 복구할 수 없으므로 원장 파일을 보존한다. 실행마다 수동 동기화하며 백그라운드 예약은 없다. 공개 저장소에는 민감한 명령, 데이터나 거래 내역을 넣지 않는다.

## 판정과 한계

고정 시드 17, 무작위 대조 방향, 100ms 주문 지연, 앞선 수량 2, 주문 크기 3, 양쪽 체결 단위당 수수료 1틱, 양쪽 지정가 개선 1틱을 가정했다. 합성 입력은 의도적으로 첫 초에 신호 방향을 더한다. 1초 방향 점수 합계 195와 대조군 9의 차이는 파이프라인 확인용이다. 실제 거래소의 예측력이 아니다.

부분 진입 87회, 독립 에피소드별 미청산 잔량의 절댓값 합계 135단위였다. 최초 두 계산이 −19와 116으로 달랐다. 일괄식이 미청산분의 진입 가격 개선을 누락했다. 이를 수정하고 두 방식의 기준가 평가가 116으로 같아지는 회귀 검사를 추가했다. **116은 실현 순익이 아니다.** 잔량이 남아 `net_ticks=null`이고 체결 판정은 보류했다. 실제 시장 검증에는 동결된 거래·호가 데이터와 별도 체결 엔진이 필요하다.
