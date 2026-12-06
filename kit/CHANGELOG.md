# AGS-KIT CHANGELOG

| 버전 | 일시 (KST) | 변경 |
|---|---|---|
| 1.2.5 | 2026-12-07 | 검사 세트(PASS·FAIL·SKIP, 승인 장부, 학습 고리, `PROFILES.md` 실무 티어 단독 승인 차단) · 키 구멍 3개(`collab mark` LF 해시, `health --phase pre --who`, `--phase post --doc` 자동 부착) · `collab new`(`대상:`/`대체:`) · `collab board` · 장부 첫 관측 시각 린트 `R11` · `R7 r2` 호칭 별칭 인정 · Sprint Canon `ledger new/check/publish` + `C38` + `context` LATEST 우선 · `public-audit`(`--strict`/`--tag`/`--deny-file`, 작업물 디렉터리 차단) · AGS-CI `edited·labeled·unlabeled` |
| 1.2.4 | 2026-11-28 | §24 시크릿 격리 · `C37` 평문 시크릿(`secret_scan`, `--only`) · 설치 스크립트 `.env*`·`.dev.vars*` gitignore · 시험 `test_c37.py` |
| 1.2.3 | 2026-11-24 | `health`(레포 또는 `--collab` 폴더 채점: 100점, 🔴 -10·🟡 -2·호칭 -1·사전사후 누락 -2, 합격 🔴0 그리고 `--min` 80, 결과 지문 12자리, `--upto`로 같은 범위). C34 호칭(단독 코드·쓰지 말 것), C35 사전·사후 점검 줄. collab R9·R10(`HEALTH_SINCE` 이후 문서). `init`이 `worklog/NAMING.md`(방식 A·B·C) 생성, doctor 확인. `collab_results`로 분리(health가 장부를 건드리지 않음). 보강(안티HQ 채점 대조에서 발견): `--upto` 범위 밖 문서를 R6 "사라짐"으로 잘못 판정하던 것 수정 (파일이 실제로 없을 때만 R6) |
| 1.2.2 | 2026-11-24 | `share new|import|index|fleet`(AGS-SHARE, `.agentshare/` 번호 문서·자동 INDEX, 옛 TURN·REPORT 이름도 목차에), `context`에 공유 구역 현재 상태, C31(🟢 Task 워크스루 연결)·C32(24시간 대기 턴)·C33(gitignore). `hash`: 적용 범위 줄 경로를 `<REPOS_ROOT>`로 바꿔 계산 + 자리표시자 경고. doctor: `.agentshare/` gitignore·폴더, 글로벌 룰 적용 범위. 설치: `#Requires -Version 7`(UTF-8 BOM, 5.1에서 안내 후 멈춤), `??` 제거, 공유 구역 생성, `install_all`이 `-Init` 전달 (worklog 없는 레포 C0 🔴로 커밋 막힘 방지) |
| 1.2.1 | 2026-11-23 | C29 같은 이름의 배포 설정 중복(wrangler toml·json·jsonc, cron·route 비교), C30 운영 확인·실측 범위(운영 배포·인프라 파일 변경 Task의 `운영 확인:`/`운영 미확인:` 줄, 명령 없는 "실측"). C26 보정: 원격 HEAD가 다른 브랜치를 가리켜도 `main`·`master`는 기본 브랜치, 기본 브랜치의 지난 커밋은 🟡(지금 커밋은 🔴) — 실제 레포 읽기 전용 실행에서 발견 |
| 1.2.0 | 2026-11-23 | 공개 저장소 `kit/`로 이관(태그 고정). C17~C25: 구현 상태(@impl ↔ IMPLEMENTATION), 화면 노출 MOCK, 결함(DEFECTS), 운영 배포 ≥P1, 작업 모드 마크·단독 모드, 주인 없는 미커밋, 🟢 무커밋, 같은 폴더 브랜치 불일치, 원격에 없는 커밋·배포 SHA. 컨텍스트 팩 git 블록 + 열린 결함·남은 구현 상단 배치(AG P2). `new-id IMP|DEF`(AG P3), 에이전트 코드 등록제(`[A-Z]{2}` + 등록 확인), `terms`(TERMS.md 상수 비교), `check --summary`(CI Job Summary), JSON `agentkit-check/2`(open_defects·open_impls·git, AG CQ2). 훅을 `commit-msg`로 교체(메시지의 TaskID를 C23에 반영). AGS-CI 태그 고정·해시 비교. `install_all.ps1`. doctor: 모드 열, CI 고정, `.gitattributes`. **보강**(다른 팀 사례·직접 전달 분석): C26 남의 잠금 브랜치 커밋, C27 목록 Append-Only, C28 근거 없는 단정, `collab` 명령 R1~R8 |
| 1.1.2 | 2026-11-23 | C11에 '같은 TaskID의 worklog만 고친 후속 커밋' 경고 |
| 1.1.1 | 2026-11-23 | Antigravity 실전 검수 반영, `doctor`, 설치 스크립트, pre-commit 훅, CI 필수 검사 |
| 1.1.0 | 2026-11-23 | 최초: init · new-id · context · check(C1~C16) · hash |
