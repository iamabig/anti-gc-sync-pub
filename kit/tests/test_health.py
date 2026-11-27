"""검사 세트 시험 (AGS-KIT v1.2.5): PASS·FAIL·SKIP 집계, 승인 장부(왜·배운 것·만료·공동 승인), 사전·사후 비교, 학습 고리, 공유 폴더 예외.
사용: python -I kit/tests/test_health.py kit/agentkit.py
"""
import sys, os, subprocess, tempfile, shutil, re

sys.stdout.reconfigure(encoding="utf-8")
KIT = os.path.abspath(sys.argv[1])
ok = fail = 0
ENV = {k: v for k, v in os.environ.items() if k not in ("CI", "GITHUB_ACTIONS")}


def sh(cwd, *a):
    return subprocess.run(list(a), cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=ENV)


def health(cwd, *extra):
    return sh(cwd, sys.executable, "-I", KIT, "health", *extra).stdout


def check(name, cond, out=""):
    global ok, fail
    ok += bool(cond); fail += not cond
    print(("PASS" if cond else "FAIL"), name)
    if not cond and out:
        print("   " + "\n   ".join(out.splitlines()[:14]))


def unapproved(out, cid):
    return re.search(r"^\s+- " + cid + r" (FAIL|SKIP)", out, re.M) is not None


def new_repo():
    d = tempfile.mkdtemp(prefix="hl-")
    sh(d, "git", "init", "-q"); sh(d, "git", "config", "user.email", "t@t"); sh(d, "git", "config", "user.name", "t")
    sh(d, sys.executable, "-I", KIT, "init", "--who", "US")
    open(os.path.join(d, ".gitignore"), "w").write(".env\n.agentshare/\n")
    os.makedirs(os.path.join(d, ".agentshare"), exist_ok=True)
    sh(d, "git", "add", "-A"); sh(d, "git", "commit", "-qm", "init worklog")  # [TaskID] 없음 → C1 FAIL(경고)
    return d


def approvals(d, rows):
    head = "| 일시 | 점검 | 결과 | 대상 | 왜 승인했나 | 배운 것 | 다음 장치 | 만료 | 승인 | 모델 |\n|---|---|---|---|---|---|---|---|---|---|\n"
    open(os.path.join(d, "worklog", "APPROVALS.md"), "w", encoding="utf-8").write("# APPROVALS\n\n" + head + "\n".join(rows) + "\n")


T = "2026-11-28 06:00"
d = new_repo()
try:
    out = health(d, "--today", T)
    check("1 요약 줄: 검사 N/M · PASS · FAIL · SKIP", re.search(r"검사 \d+/\d+ · PASS \d+ · FAIL \d+ .*SKIP \d+", out), out)
    check("2 C1 FAIL(경고)이 미승인으로 보임", unapproved(out, "C1"), out)
    check("3 감점 점수 줄이 없음", "/100" not in out and "-10씩" not in out, out)

    approvals(d, ["| 2026-11-28 05:50 | C1 | FAIL | * | 설치 커밋은 Task 전 | 설치 커밋도 [TaskID]로 | 설치 문서에 TaskID 단계 | 2026-12-05 | 클로드HQ | m1 |"])
    out = health(d, "--today", T)
    check("4 경고급 점검 전체 승인(*) → 넓은 승인", not unapproved(out, "C1") and "넓은 승인 1점검" in out, out)

    approvals(d, ["| 2026-11-28 05:50 | C1 | FAIL | * | 설치 커밋은 Task 전 | — | 없음 | 2026-12-05 | 클로드HQ | m1 |"])
    out = health(d, "--today", T)
    check("5 배운 것이 빈 승인은 효력 없음", unapproved(out, "C1") and "효력 없는 승인 1줄" in out, out)

    approvals(d, ["| 2026-11-01 05:50 | C1 | FAIL | * | 이유 | 배운 것 | 장치 | 2026-11-10 | 클로드HQ | m1 |"])
    out = health(d, "--today", T)
    check("6 만료된 승인은 효력 없음", unapproved(out, "C1") and "만료 2026-11-10" in out, out)

    approvals(d, ["| 2026-11-28 05:40 | C1 | FAIL | * | 이유 | 배운 것 | 장치 | | 클로드HQ | m1 |"])
    out = health(d, "--today", "2026-12-10 06:00")
    check("7 만료 칸이 비면 기본 7일", unapproved(out, "C1") and "기본 7일" in out, out)

    # 차단급: .env를 올림 → C37 🔴
    open(os.path.join(d, ".env"), "w").write("X=1\n")
    sh(d, "git", "add", "-f", ".env"); sh(d, "git", "commit", "-qm", "env")
    out = health(d, "--today", T)
    fp = re.search(r"- C37 FAIL·차단 \[([0-9a-f]{8})\]", out)
    check("8 차단급 FAIL은 '차단'으로 표시", fp, out)
    if fp:
        approvals(d, [f"| 2026-11-28 05:50 | C37 | FAIL | {fp.group(1)} | 시험 | 시험 | 시험 | 2026-12-05 | 클로드HQ | m1 |"])
        out = health(d, "--today", T)
        check("9 차단급을 한 HQ만 승인 → 여전히 미승인", unapproved(out, "C37"), out)
        approvals(d, [f"| 2026-11-28 05:50 | C37 | FAIL | * | 시험 | 시험 | 시험 | 2026-12-05 | 클로드HQ+안티HQ | m1 |"])
        out = health(d, "--today", T)
        check("10 차단급은 점검 전체(*) 승인 불가", unapproved(out, "C37"), out)
        approvals(d, [f"| 2026-11-28 05:50 | C37 | FAIL | {fp.group(1)} | 시험 | 시험 | 시험 | 2026-12-05 | 클로드HQ+안티HQ | m1 |"])
        out = health(d, "--today", T)
        check("11 차단급을 두 HQ가 항목 지문으로 승인 → 승인됨", not unapproved(out, "C37"), out)
    sh(d, "git", "rm", "-q", "--cached", ".env"); sh(d, "git", "commit", "-qm", "rm env")

    # 사전·사후
    approvals(d, ["| 2026-11-28 05:50 | C1 | FAIL | * | 이유 | 배운 것 | 장치 | 2026-12-05 | 클로드HQ | m1 |",
                  "| 2026-11-28 05:51 | C1 | FAIL | * | 다시 | 또 배움 | 장치 | 2026-12-05 | 안티HQ | m2 |"])
    health(d, "--phase", "pre", "--today", T)
    open(os.path.join(d, "a.txt"), "w").write("x")
    sh(d, "git", "add", "a.txt"); sh(d, "git", "commit", "-qm", "no task id")
    out = health(d, "--phase", "post", "--today", T)
    check("12 사후: 이번에 생긴 FAIL이 잡힘", re.search(r"이번에 생긴 FAIL [1-9]", out), out)
    check("13 이번에 생긴 FAIL은 승인(*)이 있어도 불합격", "🔴 불합격" in out and "새로 만든 FAIL" in out, out)
    check("14 학습: 같은 점검 승인 2회 → 장치 필요", "C1 승인 2회 → 장치 필요" in out, out)
    check("15 모델별 승인 수", "모델별 승인 수: m1 1 · m2 1" in out, out)
    check("16 기록 줄은 '사후 점검:'으로", "`사후 점검: agentkit.py health → 세트" in out, out)
finally:
    shutil.rmtree(d, ignore_errors=True)

# 공유 폴더: BOARD.md 이름 예외(R8), 워커마크 줄 호칭 예외(R9), 새 형식 점검 줄(R10)
c = tempfile.mkdtemp(prefix="hc-")
try:
    open(os.path.join(c, "BOARD.md"), "w", encoding="utf-8").write("# BOARD\n")
    open(os.path.join(c, "TURN-001-01_CL_x.md"), "w", encoding="utf-8").write(
        "# TURN-001-01\n\n| 쓴쪽 | 일시 (OS 시계, KST) | 주제 | 상태 | 다음 턴 |\n|---|---|---|---|---|\n| CL | 2026-11-28 05:00 | x | 🟡 | 안티HQ |\n\n"
        "## 근거\n- 실측: 시험\n- 사전 점검: `agentkit.py health --collab c` → 세트 1.2.5 · 검사 10/10 · PASS 10\n"
        "- 사후 점검: `agentkit.py health --collab c` → 세트 1.2.5 · 검사 10/10 · PASS 10\n\n"
        "<!-- AGS-WM v1 | who=CL | model=m | at=2026-11-28 05:00 | read=- | step=- -->\n")
    out = health(c, "--collab", c, "--today", T)
    check("17 공유 폴더 BOARD.md는 이름 점검에서 빠짐", "R8" not in out.split("판정")[1], out)
    check("18 워커마크 줄은 호칭 점검에서 빠짐", not unapproved(out, "R9"), out)
    check("19 새 형식 '검사 N/M' 점검 줄 인정 (R10)", not unapproved(out, "R10"), out)
    check("20 공유 폴더 합격", "🟢 합격" in out, out)
finally:
    shutil.rmtree(c, ignore_errors=True)

print(f"결과 {ok}/{ok + fail}")
sys.exit(1 if fail else 0)
