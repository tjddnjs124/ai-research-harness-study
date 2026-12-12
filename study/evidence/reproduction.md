# 10 · 근거 원장과 재현 절차

[목차](../README.md) · 2026-12-12 KST 조사 · [Cinna Davis](https://itsdavis.com/) · [원 저장소](https://github.com/1337isnot1337/solved-conjectures)

## 시점 고정

| 근거 | 참조 | 용도 |
|---|---|---|
| X | [게시물 2131479205196316831](https://x.com/1337isnot1337/status/2131479205196316831) | 워커 설정의 자기보고, 시각 기준 |
| 이전 조사 | [c413381fe43ac9856be7bc2033d170a82df9c7de](https://github.com/1337isnot1337/solved-conjectures/blob/c413381fe43ac9856be7bc2033d170a82df9c7de/README.md) | 202건 기준 |
| main | [080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/README.md) | 206건 공개 목록과 검증 코드 |
| research | [9adeb68886efc95178266cfa2a164b0bbe0310a2](https://github.com/1337isnot1337/solved-conjectures/blob/9adeb68886efc95178266cfa2a164b0bbe0310a2/AGENTS.md) | 홈랩·반복·예외 지침 |
| 통합 후보 | [d51ee295b22956b97577ed504698a04a243e261a](https://github.com/1337isnot1337/solved-conjectures/blob/d51ee295b22956b97577ed504698a04a243e261a/README.md) | 282건 후보 목록. 조회 시 [PR #1695](https://github.com/1337isnot1337/solved-conjectures/pull/1695) 열림 |
| 운영 기록 | [예외](https://github.com/1337isnot1337/solved-conjectures/issues/156#issuecomment-7632580264) · [조율](https://github.com/1337isnot1337/solved-conjectures/issues/156#issuecomment-7633100070) · [대조](https://github.com/1337isnot1337/solved-conjectures/issues/156#issuecomment-7647304457) | 규칙과 현장 보고를 구별 |

커밋은 불변 참조다. 브랜치, 이슈 본문, PR 상태와 X 게시물은 바뀔 수 있다. 여러 요청이 완전히 같은 시각에 실행된 원자적 스냅샷은 아니다. PR 본문에 보고된 홈랩 75단계 검증과 63개 원본 PR 전체는 독립 재실행하지 않았다.

## 데이터가 만들어진 방법

- [events.csv](events.csv)는 UTC 2026-12-11 18:00:18 이상, 12일 02:00:18 미만을 1시간씩 나눠 이슈와 PR을 따로 조회했다. 각 요청은 생성 시각 오름차순, 최대 100개였다. 한 요청의 최댓값은 54다. URL에서 종류를 확인하고 저장소 내 공유 번호 #1342~#1681에 누락·중복이 없는지 검사했다. 비공개 실행, 댓글, 커밋은 집계 대상에서 빠진다.
- [closed.csv](closed.csv)는 발표 후 6시간에 **생성된** PR 중 조사 시 닫힌 8개를 개별 조회했다. 병합 시각이 비어 있으면 병합 없이 종료된 기록이다.
- [manuscripts.csv](manuscripts.csv)는 main의 날짜별 목록에서 PR 번호 19개를 추출해 개별 조회했다. [paths.json](paths.json)은 각 PR의 페이지 전체 변경 경로, [integration.json](integration.json)은 통합안의 경로다. [blob-sample.csv](blob-sample.csv)는 원 PR head와 통합 후보의 Git 파일 객체 ID를 대조한 표본이다.
- [catalogue.csv](catalogue.csv)는 README 세 개의 Git blob SHA를 확인한 뒤 Results 표의 slug를 연결했다. 빈칸은 해당 순위표에 없음, none은 등재됐으나 Lean 미검증을 뜻한다. 이름 변경은 삭제와 추가로 보일 수 있다.
- [summary.json](summary.json)은 아래 코드로 다시 생성할 수 있다. 무결성 해시는 같은 폴더의 SHA256SUMS에 있다.

## 오프라인 검증

저장소 루트에서 실행한다. Python 3.10 이상 표준 라이브러리만 사용한다.

```sh
python3 study/tools/replay.py --check
python3 -m unittest discover -s study/tests -v
(cd study/evidence && shasum -a 256 -c SHA256SUMS)
```

## GitHub에서 대조하기

Git과 GitHub CLI가 있는 환경에서 실행한다. 첫 명령은 시간 구간 하나의 예시다. 이슈와 PR 구분자를 바꾸고 양쪽 경계를 한 시간씩 이동한다. 현재 상태가 바뀌어도 생성 시각은 비교할 수 있다.

```sh
repo=1337isnot1337/solved-conjectures
gh api -X GET search/issues -f q="repo:$repo is:issue created:2026-12-11T20:00:18Z..2026-12-11T21:00:17Z" -f sort=created -f order=asc -F per_page=100 --jq '.total_count'
gh api --paginate "repos/$repo/pulls/1695/files?per_page=100" --jq '.[].filename' | sort -u | wc -l
tmp=$(mktemp -d)
for ref in c413381fe43ac9856be7bc2033d170a82df9c7de 080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5 d51ee295b22956b97577ed504698a04a243e261a
do
  gh api "repos/$repo/contents/README.md?ref=$ref" -H 'Accept: application/vnd.github.raw+json' > "$tmp/$ref.md"
done
python3 study/tools/catalogue.py "$tmp/c413381fe43ac9856be7bc2033d170a82df9c7de.md" "$tmp/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5.md" "$tmp/d51ee295b22956b97577ed504698a04a243e261a.md" > "$tmp/rebuilt.csv"
diff -u study/evidence/catalogue.csv "$tmp/rebuilt.csv"
```

## 직접 실행한 검사

Python 3.12.16, 일반 모드의 assert 활성화, `-I` 격리 옵션으로 실행했다. main의 [목록 검사기](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/scripts/check_readme_verification.py)를 main과 후보 README에 각각 적용했다. 결과는 206건과 282건 통과다. 같은 검사기를 두 문서에 사용했다.

| [#917 검사](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-917-critical-graphs/verify.py) 입력 | 정점 | 간선 | 교차 간선 | 결과 |
|---|---:|---:|---:|---|
| 3, 3 | 59 | 502 | 243 | 양방향 통과 |
| 4, 3 | 77 | 898 | 486 | 양방향 통과 |
| 5, 3 | 95 | 1,410 | 810 | 양방향 통과 |
| 5, 5 | 195 | 7,530 | 6,250 | 양방향 통과 |

교차 간선 합계 7,789개에 양방향 15,578개 증인 색칠을 검사했다. [#584 검사](https://github.com/1337isnot1337/solved-conjectures/blob/080f6dbb8651f7b48dcdc600b2a7ac0d657a94d5/results/erdos-584-strong-c6/check.py)는 차원 항등식, 행 호환성, 분리 방향, 지표합을 모두 통과했다. 두 프로그램은 원본 소스를 별도로 읽고 임시 공간에서 실행했다. 전체 정리의 독립 증명, Lean 전체 빌드, 외부 동료 심사는 포함하지 않는다.

고정된 main을 체크아웃한 원본 저장소에서 재현할 명령은 다음과 같다.

```sh
python3 -I scripts/check_readme_verification.py
python3 -I results/erdos-917-critical-graphs/verify.py
python3 -I results/erdos-584-strong-c6/check.py
```
