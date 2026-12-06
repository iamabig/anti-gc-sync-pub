# PUBLIC_RELEASE_GUIDE — 공개 깃 개인정보·환경 유출 방지 관문 (AGS v1.2.5)

> 한 줄: **공개 저장소에 올릴 때는 시크릿뿐 아니라 이메일·로컬 경로·개인 핸들·비공개 레포명·본부 이름·작업 기록(`worklog/`)까지 사전·사후 자동 점검합니다.**
> 도구: `python -B kit/agentkit.py public-audit --strict --deny-file <로컬비공개파일>`

---

## 1. 공개 금지 항목 (8대 유출 패턴)

| # | 항목 | 허용(자리표시자) | 금지 예 |
|---|---|---|---|
| 1 | 실제 이메일 | `user@example.com`, `noreply@anthropic.com` | 개인/회사 이메일 원문 |
| 2 | OS 로컬 절대 경로 | `<REPOS_ROOT>`, `<공유 폴더>` | `C:\Users\<사용자>\...`, `/Users/...`, `/home/...` |
| 3 | 계정 ID·개인 핸들 | `<계정>`, `<사용자>` | 로컬 `--deny-file`에 등록된 계정·핸들 |
| 4 | 비공개 레포 이름 | `시범 레포`, `<레포 이름>` | 실제 프로젝트·서비스 이름 |
| 5 | 본부 폴더·내부 경로 | `클로드HQ`, `안티HQ` (호칭) | 내부 본부 폴더명, 사설 루트 폴더명 |
| 6 | SSH 별칭 | `<SSH 별칭>` | `github.com-<계정>` 형태 별칭 |
| 7 | 사설 IP·내부 도메인 | `example.com`, `<내부 주소>` | `192.168.x.x`, `10.x.x.x`, `.internal`, `.local` |
| 8 | 시크릿·레포 작업물 | `.env.example` (이름만) | `C37` 패턴 일체, **`worklog/`·`.agentkit/`·`.agentshare/`·`__pycache__/`** |

- **원칙**: 공개 저장소에는 `.env`나 평문 시크릿이 전역·로컬 어디에도 들어가지 않도록 `.gitignore`에 `.env*`, `.dev.vars*`, `secrets/`를 기본 차단합니다. 금지 단어 목록(`--deny-file`) 등 로컬 전용 비공개 파일은 **절대 git에 추적시키지 않고** `.gitignore`된 `secrets/` 또는 저장소 밖 로컬 경로에만 보관합니다.

---

## 2. 릴리스 전·후 필수 절차

### 2-1. Push 전 사전 검사 (Pre-Push, 필수)
```powershell
python -B kit/agentkit.py public-audit --strict --deny-file <로컬_금지목록.txt>
```
- 추적 파일 + 작업 트리를 모두 검사합니다.
- 공개 저장소 작업 트리에 `worklog/`, `.agentkit/`, `.agentshare/`가 있거나, `--deny-file` 자체가 저장소 안에 있으면 즉시 **차단(`Exit 1`)** 됩니다.
- `🔴 0`을 확인하기 전에는 `git push`를 실행하지 않습니다.

### 2-2. 태그 발행 후 사후 재검사 (Post-Tag, 필수)
```powershell
python -B kit/agentkit.py public-audit --tag v1.2.5 --strict --deny-file <로컬_금지목록.txt>
```
- 원격(`origin`)에 해당 태그가 있으면 먼저 태그를 동기화해 **원격 기준 태그 트리(`git ls-tree -r <tag>`)를 직접 내려받아 재검사**합니다.
- 사후 검사 결과(`FAIL 0`)와 태그 키 SHA-256을 릴리스 보고서 근거 절에 남깁니다.
