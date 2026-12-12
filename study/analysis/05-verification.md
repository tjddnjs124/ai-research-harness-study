# 05 · 검증이 보장하는 것과 남겨 두는 것

[목차](../README.md) · [원본 검사 안내](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/docs/verification.md) · [재실행 기록](../evidence/reproduction.md)

| 층 | 근거 | 통과가 의미하는 범위 |
|---|---|---|
| 명제와 선행연구 | 원문 버전, 반례, 저자 검토 | 검색한 범위의 대상 일치와 신규성 |
| 서면 논증 | 증명, 반론, 독립 검토 기록 | 누가 어떤 논증을 읽었는가 |
| 계산 | Python·C++ 검증기와 입력 | 검사한 조건, 유한 집합 또는 증명서 |
| Lean | 정리 선언, 의존성, 공리 감사, 커널 재검사 | 실제 형식화한 명제 |
| 문서와 사이트 | 수식, 상태, 색인, 링크 검사 | 전달되는 내용과 표기의 일관성 |
| 배포 | 병합 SHA, 실제 사이트 manifest | 특정 공개본에 결과가 포함됐는가 |

## 코드에서 확인한 절차

1. [목록 검사기](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/check_readme_verification.py)는 Results의 네 열을 왼쪽 묶음부터 순서대로 읽는다. 중복 slug, 잘못된 상태 기호와 공동 순위 오류를 거부한다. 이 검사 하나로 표의 ✅가 실제 증명과 일치한다고 확정할 수 없다.
2. [계산 워크플로](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/.github/workflows/verify.yml)는 push와 PR에서 Python 3.12로 결과별 프로그램을 실행한다. 같은 ref에 대한 동시성 그룹과 `cancel-in-progress: false`가 명시돼 있다. 이것으로 전체 워커 수나 대기 원인은 알 수 없다.
3. [수식 대조기](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/check_github_math.py)는 원문 수식과 GitHub가 렌더러에 넘기는 수식을 비교한다. [문서 검사](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/check_lean_docs.py)는 Lean이 없는 Markdown에도 적용된다. [빌드](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/build_site.py)와 [사이트 검사](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/check_site.py)에서 생성물의 링크·내용과 접근성 등을 추가로 검사한다.
4. [상시 지침](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/AGENTS.md)은 main의 필수 검사로 `markdown`과 `github-math`를 지정한다. `build`와 `verification-emojis`가 실행되면 이 역시 기다린다. 실제 GitHub 관리자 설정은 독립 조회하지 않았다. 기준 커밋이 바뀌면 최종 후보를 다시 검사해야 한다.
5. 병합 뒤 [카탈로그 출처](https://itsdavis.com/solved-conjectures/catalogue-provenance.json)와 [배포 명세](https://itsdavis.com/solved-conjectures/build-manifest.json)를 확인하는 것이 원본 절차다. 이번 조사에서는 해당 시점의 실서비스 동기화 여부를 판정하지 않았다.

## Lean 검증 경계

[고정 도구 버전](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/lean/lean-toolchain)은 Lean 4.35.0이다. [검증 스크립트](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/verify_lean.sh)는 등록 모듈을 바탕으로 빌드한 뒤 `ProofAudit.lean`을 실행하고 [재검사 도구](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/replay_lean.py)로 넘긴다. 사전 빌드만 수행하는 경로는 전체 검증이 더 필요하다고 출력한 뒤 정상 종료한다. 따라서 프로세스 종료 코드 0과 전체 증명 완료를 별도 기록해야 한다.

원본은 허용되는 전이적 공리를 `propext`, `Classical.choice`, `Quot.sound`로 제한한다. 미해결 가정, `sorry`, 사용자 공리, 네이티브 계산 공리에 기대어 완료 처리하지 않는다. 조건부 보조정리나 작은 유한 범위 확인에서 원래 정량자까지 일반화할 수 없다.

## 실제로 드러난 검사 실패 패턴

- [#1360](https://github.com/1337isnot1337/solved-conjectures/issues/1360)에서는 텍스트 치환으로 수식 구분자와 문단이 손상됐다. 수학적 결론이 같아도 독자에게 전달된 문장이 달라질 수 있다.
- [#1695](https://github.com/1337isnot1337/solved-conjectures/pull/1695)의 #1417 수정 기록은 보조 검색이 시작점에서 탐색을 건너뛸 수 있었음을 지적한다. 양쪽 첫 선택이 실제로 실행됐는지 확인하고 예전 조건으로 되돌리면 실패하는 검사를 추가했다고 한다. 이 회귀검사는 작성자의 보고다.
- [#584 검사 코드](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-584-strong-c6/check.py)는 일부 열을 의도적으로 지워 실제 충돌이 생기는지 확인한다. 이 음성 대조가 포함된 검사는 이번 조사에서 실행했다.

## 권장 판정 형식

각 결과는 `scope`, `review`, `computation`, `formalization`, `merge`, `deployment`로 나누어 기록한다. 예를 들어 #917은 9색 범위, 저자 자체 점검, 유한 계산 재실행 통과, Lean 없음, 병합 확인, 이 조사에서 배포 미확인이다. 짧은 녹색 표시 하나로 압축하면 마지막 세 항목의 차이가 사라진다.
