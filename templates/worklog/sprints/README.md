# Sprint Canon — 스프린트 원장 (`worklog/sprints/`, CONTRACT §25)

> 한 줄: 진행 중 기록은 `worklog/tasks/`에 길게 남기더라도, **다음 세션이 처음 읽는 것은 머지 뒤 발행한 한 장짜리 원장(`LATEST.md`)** 뿐입니다.

## 모드 선택 (`.agentkit/config.json`)
- **기본 (`canon`, C38 🟡)**: 작은 레포·단독 작업 권장. 원장 누락 시 경고만 냅니다.
- **업그레이드 (`ledgergate`, C38 🔴)**: 세션 3개 이상·운영 배포 잦은 레포 권장. 원장 빚(마지막 원장 이후 커버되지 않은 main 커밋)이나 형식 누락 시 CI/커밋을 차단합니다.
  ```json
  { "canon": { "mode": "ledgergate" } }
  ```

## 수명주기 (S0 → S4)
1. `python .agentkit/agentkit.py ledger new <slug> --who <코드>` — 새 원장 초안 생성 (`SPRINT-YYYYMMDD_<slug>.md`)
2. 작업 진행 중 변경·결정 카드(`전 / 바꿈 / 후`)·폐기안(`무효가 된 것`) 정리 (외부 동기화 커밋은 `§1 외부 동기화`로 묶어 기록)
3. 머지 후 `python .agentkit/agentkit.py ledger publish worklog/sprints/SPRINT-YYYYMMDD_<slug>.md` — `🟢 발행` 전환 및 `LATEST.md` 포인터 갱신
4. `python .agentkit/agentkit.py ledger check` — 원장 빚·필수 섹션 점검 (`check` C38에 포함)
