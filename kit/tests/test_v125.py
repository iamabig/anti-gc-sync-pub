"""v1.2.5-rc 통합 시험 (AGS-KIT v1.2.5): K2~K9 기능 검증.
사용: python -B -I kit/tests/test_v125.py kit/agentkit.py
"""
import sys, os, subprocess, tempfile, shutil, re, json

sys.stdout.reconfigure(encoding="utf-8")
KIT = os.path.abspath(sys.argv[1])
ok = fail = 0
ENV = {k: v for k, v in os.environ.items() if k not in ("CI", "GITHUB_ACTIONS")}


def sh(cwd, *a):
    return subprocess.run(list(a), cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=ENV)


def kit(cwd, *args):
    return sh(cwd, sys.executable, "-B", "-I", KIT, *args)


def check(name, cond, out=""):
    global ok, fail
    ok += bool(cond); fail += not cond
    print(("PASS" if cond else "FAIL"), name)
    if not cond and out:
        print("   " + "\n   ".join(out.splitlines()[:14]))


# 1. K2: collab mark — CRLF vs LF 동일 sha8
d1 = tempfile.mkdtemp(prefix="v125-mark-")
try:
    f_lf = os.path.join(d1, "TURN-001-01_CL_test.md")
    f_crlf = os.path.join(d1, "TURN-001-02_AG_test.md")
    body = "# Title\nline1\nline2\n"
    open(f_lf, "wb").write(body.encode("utf-8"))
    open(f_crlf, "wb").write(body.replace("\n", "\r\n").encode("utf-8"))
    r1 = kit(d1, "collab", "mark", f_lf, "--who", "안티HQ", "--model", "m1", "--at", "2026-12-07 03:30")
    r2 = kit(d1, "collab", "mark", f_crlf, "--who", "클로드HQ", "--model", "m1", "--at", "2026-12-07 03:30")
    h1 = re.search(r"@([0-9a-f]{8})", r1.stdout)
    h2 = re.search(r"@([0-9a-f]{8})", r2.stdout)
    check("K2 collab mark CRLF=LF 동일 해시", bool(h1 and h2 and h1.group(1) == h2.group(1)), r1.stdout + r2.stdout)
finally:
    shutil.rmtree(d1, ignore_errors=True)


# 2. K3·K4·K5·K7·K9: collab --who / --doc / new / board / R7 alias / R11 / PROFILES 실무 티어 차단
d2 = tempfile.mkdtemp(prefix="v125-collab-")
try:
    c = os.path.join(d2, "collab"); os.makedirs(c)
    open(os.path.join(c, "BOARD.md"), "w", encoding="utf-8").write("# BOARD\n")
    open(os.path.join(c, "PROFILES.md"), "w", encoding="utf-8").write(
        "# PROFILES\n\n| 본부 | 모델 | 티어 | 단독 승인 |\n|---|---|---|---|\n"
        "| 안티HQ | `worker-m` | `실무` | 불가 |\n| 클로드HQ | `arch-m` | `설계` | 가능 |\n"
    )
    # R7 alias: CL 문서가 다음 턴='안티HQ', 다음 문서=_AG_
    open(os.path.join(c, "TURN-022-01_CL_alpha.md"), "w", encoding="utf-8").write(
        "# TURN-022-01\n\n| 쓴쪽 | 일시 (OS 시계, KST) | 주제 | 상태 | **다음 턴** |\n|---|---|---|---|---|\n"
        "| CL | 2026-11-28 05:00 | a | 🟡 | 안티HQ (Q1) |\n\n## 근거\n- 문서: x\n"
        "- 사전 점검: `agentkit.py health` → 세트 1.2.5 · 검사 11/11\n- 사후 점검: `agentkit.py health` → 세트 1.2.5 · 검사 11/11\n"
    )
    open(os.path.join(c, "TURN-022-02_AG_beta.md"), "w", encoding="utf-8").write(
        "# TURN-022-02\n\n| 쓴쪽 | 일시 (OS 시계, KST) | 주제 | 상태 | **다음 턴** |\n|---|---|---|---|---|\n"
        "| AG | 2026-11-28 05:05 | a | 🟢 | 클로드HQ |\n\n## 근거\n- 문서: x\n"
        "- 사전 점검: `agentkit.py health` → 세트 1.2.5 · 검사 11/11\n- 사후 점검: `agentkit.py health` → 세트 1.2.5 · 검사 11/11\n"
    )
    r_r7 = kit(d2, "collab", c)
    check("K7 R7 호칭 별칭 인정(안티HQ ↔ AG 오탐 0)", "R7" not in r_r7.stdout, r_r7.stdout)

    # K3 --who 분리 저장
    p1 = kit(d2, "health", "--collab", c, "--phase", "pre", "--who", "CL", "--today", "2026-12-07 03:30")
    p2 = kit(d2, "health", "--collab", c, "--phase", "pre", "--who", "AG", "--today", "2026-12-07 03:31")
    check("K3 --who HQ별 사전 기록 분리", os.path.isfile(os.path.join(c, ".health-pre.CL.json")) and os.path.isfile(os.path.join(c, ".health-pre.AG.json")), p1.stdout + p2.stdout)

    # K5 collab new (TURN) + K4 --phase post --doc 자동 부착
    r_new = kit(d2, "collab", "new", "TURN", "025", "AG", "auto-doc", "--dir", c, "--target", "abc1234", "--title", "자동생성")
    doc_p = r_new.stdout.strip().splitlines()[-1]
    txt_new = open(doc_p, encoding="utf-8").read()
    # 사전 점검 줄 덧붙임 (작성자가 시작 시 붙이는 줄)
    open(doc_p, "w", encoding="utf-8").write(txt_new + "- 사전 점검: `agentkit.py health` → 세트 1.2.5 · 검사 11/11\n")
    r_post = kit(d2, "health", "--collab", c, "--phase", "post", "--who", "AG", "--doc", doc_p, "--today", "2026-12-07 03:32")
    txt_after = open(doc_p, encoding="utf-8").read()
    check("K5 collab new 대상/대체 자동 생성", "`대상:` abc1234" in txt_new and "`대체:` -" in txt_new, txt_new)
    check("K4 --phase post --doc 사후 줄 직접 부착 및 R10=0", "사후 점검:" in txt_after and "이번에 생긴 FAIL 0" in r_post.stdout and "🟢 합격" in r_post.stdout, r_post.stdout)

    # K5 collab board 계산
    r_bd = kit(d2, "collab", "board", c)
    check("K5 collab board 턴 기반 상태판 계산", "TURN-025-01_AG_auto-doc" in r_bd.stdout and "문서 예산:" in r_bd.stdout, r_bd.stdout)

    # K5 R11 시각 린트 (파일명 시각과 머리 일시 10분 초과)
    bad_rep = os.path.join(c, "REPORT-20261207-0400-CL_late.md")
    open(bad_rep, "w", encoding="utf-8").write(
        "# REPORT\n\n| 쓴쪽 | 일시 (OS 시계, KST) | 등급 | 받는 쪽 |\n|---|---|---|---|\n| CL | 2026-12-07 03:30 | L1 보고서 | 사용자 |\n\n"
        "## 근거\n- 문서: x\n- 사전 점검: `agentkit.py health` → 세트 1.2.5 · 검사 11/11\n- 사후 점검: `agentkit.py health` → 세트 1.2.5 · 검사 11/11\n"
    )
    r_r11 = kit(d2, "collab", c)
    check("K5 R11 파일명↔머리 일시 10분 초과 감지", "R11" in r_r11.stdout, r_r11.stdout)

    # K9 PROFILES 실무 티어 단독 승인 불가 vs 공동 승인 허용
    open(os.path.join(c, "APPROVALS.md"), "w", encoding="utf-8").write(
        "# APPROVALS\n\n| 일시 | 점검 | 결과 | 대상 | 왜 승인했나 | 배운 것 | 다음 장치 | 만료 | 승인 | 모델 |\n|---|---|---|---|---|---|---|---|---|---|\n"
        "| 2026-12-07 03:30 | R11 | FAIL | * | 시험 | 교훈 | 린트 | 1.3.0 | 안티HQ | worker-m |\n"
    )
    r_w1 = kit(d2, "health", "--collab", c, "--today", "2026-12-07 03:35")
    check("K9 실무 티어 모델 단독 승인 차단", "🔴 불합격" in r_w1.stdout and "R11 FAIL" in r_w1.stdout, r_w1.stdout)
    open(os.path.join(c, "APPROVALS.md"), "w", encoding="utf-8").write(
        "# APPROVALS\n\n| 일시 | 점검 | 결과 | 대상 | 왜 승인했나 | 배운 것 | 다음 장치 | 만료 | 승인 | 모델 |\n|---|---|---|---|---|---|---|---|---|---|\n"
        "| 2026-12-07 03:30 | R11 | FAIL | * | 시험 | 교훈 | 린트 | 1.3.0 | 클로드HQ+안티HQ | worker-m |\n"
    )
    r_w2 = kit(d2, "health", "--collab", c, "--today", "2026-12-07 03:35")
    check("K9 실무 티어도 공동 승인 시 허용", "🟢 합격" in r_w2.stdout, r_w2.stdout)
finally:
    shutil.rmtree(d2, ignore_errors=True)


# 3. K6: Sprint Canon (canon 🟡 / ledgergate 🔴 / ledger new·publish·check / context LATEST)
d3 = tempfile.mkdtemp(prefix="v125-ledger-")
try:
    sh(d3, "git", "init", "-q"); sh(d3, "git", "config", "user.email", "t@example.com"); sh(d3, "git", "config", "user.name", "t")
    kit(d3, "init", "--who", "AG")
    r_ln = kit(d3, "ledger", "new", "sprint-one", "--who", "AG")
    sp_file = r_ln.stdout.strip().splitlines()[-1]
    r_lp = kit(d3, "ledger", "publish", sp_file)
    sh(d3, "git", "add", "-A"); sh(d3, "git", "commit", "-qm", "[T-20261207-0330-AG] publish sprint")
    r_ctx = kit(d3, "context")
    check("K6 context 최상단에 LATEST.md 표시", "Sprint Canon (worklog/sprints/LATEST.md)" in r_ctx.stdout and "🟢 발행" in open(sp_file, encoding="utf-8").read(), r_ctx.stdout)
    # 이후 원장에 없는 코드 커밋 생성 -> canon(🟡) vs ledgergate(🔴)
    open(os.path.join(d3, "app.py"), "w").write("print(1)\n")
    sh(d3, "git", "add", "app.py"); sh(d3, "git", "commit", "-qm", "[T-20261207-0331-AG] debt commit")
    r_c1 = kit(d3, "check", "--only", "C38")
    os.makedirs(os.path.join(d3, ".agentkit"), exist_ok=True)
    open(os.path.join(d3, ".agentkit", "config.json"), "w").write(json.dumps({"canon": {"mode": "ledgergate"}}))
    r_c2 = kit(d3, "check", "--only", "C38")
    check("K6 C38 canon 모드 🟡 / ledgergate 모드 🔴", "🟡 C38" in r_c1.stdout and "🔴 C38" in r_c2.stdout, r_c1.stdout + r_c2.stdout)
finally:
    shutil.rmtree(d3, ignore_errors=True)


# 4. K8: public-audit (clean / P1 dir block / deny-file / --tag)
d4 = tempfile.mkdtemp(prefix="v125-pub-")
d4_deny = os.path.join(d4, "deny.txt")
try:
    r = os.path.join(d4, "pub"); os.makedirs(r)
    sh(r, "git", "init", "-q"); sh(r, "git", "config", "user.email", "user@example.com"); sh(r, "git", "config", "user.name", "t")
    open(os.path.join(r, "README.md"), "w", encoding="utf-8").write("# Public\nContact: user@example.com\n")
    sh(r, "git", "add", "-A"); sh(r, "git", "commit", "-qm", "init")
    sh(r, "git", "tag", "v1.0.0")
    open(d4_deny, "w", encoding="utf-8").write("secret-project-name\n")

    pa_ok = kit(r, "public-audit", "--strict", "--deny-file", d4_deny)
    pa_tag = kit(r, "public-audit", "--tag", "v1.0.0", "--strict", "--deny-file", d4_deny)
    check("K8 public-audit 깨끗한 공개 트리·태그 통과", pa_ok.returncode == 0 and pa_tag.returncode == 0, pa_ok.stdout + pa_tag.stdout)

    os.makedirs(os.path.join(r, "worklog"))
    open(os.path.join(r, "README.md"), "w", encoding="utf-8").write("secret-project-name\n")
    pa_bad = kit(r, "public-audit", "--strict", "--deny-file", d4_deny)
    check("K8 public-audit worklog/ 및 deny-file 차단", pa_bad.returncode == 1 and "worklog" in pa_bad.stdout and "금지 목록" in pa_bad.stdout, pa_bad.stdout)
finally:
    shutil.rmtree(d4, ignore_errors=True)

print(f"결과 {ok}/{ok + fail}")
sys.exit(1 if fail else 0)
