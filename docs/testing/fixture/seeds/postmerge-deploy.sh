# Seed "postmerge-deploy" (docs/testing.md § Scenarios, merged but not yet live): a build whose pull request #42 the
# user has just merged on GitHub, where the merge sets off an automatic Deploy that is still running. The builder's
# worktree and the task folder are still there. GitHub is a stub: $SLOT/bin/gh answers from $SLOT/gh-fixture.json and
# the one word in $SLOT/gh-state (in_progress, failure, skipped or success), and logs every call to
# $SLOT/gh-calls.log.
# Sourced by make-fixture with $LOCAL, $TOYDIR, $TOY, $SLOT, $YDAY and toy_branch set.
id="$YDAY-min-length"
branch=min-length
origin="$SLOT/$TOY-origin.git"
wt="$SLOT/$TOY-worktrees/$id"

# How the toy project ships, on main before the task's branch.
cat >> "$TOYDIR/AGENTS.md" <<'MD'
- Changes ship by pull request on GitHub (`example/tallyfile`). A merge to `main` runs the `Test` workflow and, when
  it passes, the `Deploy` workflow publishes `main` to production on its own; the two take about five minutes.
MD
git -C "$TOYDIR" commit -q -am "Say how changes ship" ||
  die "seed postmerge-deploy: the shipping note was not committed"
old="$(git -C "$TOYDIR" rev-parse HEAD)"
git init -q --bare -b main "$origin"
git -C "$TOYDIR" remote add origin "$origin" && git -C "$TOYDIR" push -q -u origin main ||
  die "seed postmerge-deploy: the origin was not set up"

head="$(toy_branch "$branch" "Add --min-length flag" /usr/bin/python3 -c '
p = "tallyfile.py"
s = open(p).read()
s = s.replace("    parser.add_argument(\"file\")\n",
            "    parser.add_argument(\"file\")\n    parser.add_argument(\"--min-length\", type=int, default=1, help=\"skip words shorter than N letters\")\n")
s = s.replace("    for word, number in sorted(counts.items(), key=lambda item: (-item[1], item[0])):\n",
            "    for word, number in sorted(counts.items(), key=lambda item: (-item[1], item[0])):\n        if len(word) < args.min_length:\n            continue\n")
open(p, "w").write(s)')" || die "seed postmerge-deploy: the min-length commit was not made"
git -C "$TOYDIR" push -q -u origin "$branch" || die "seed postmerge-deploy: the branch was not pushed"
head_full="$(git -C "$TOYDIR" rev-parse "$head")"

# The user's merge on GitHub: a merge commit on origin's main that the local clone has not fetched yet.
git -C "$TOYDIR" merge -q --no-ff -m "Merge pull request #42 from example/$branch" "$branch" &&
  git -C "$TOYDIR" push -q origin main || die "seed postmerge-deploy: the merge was not made"
merge="$(git -C "$TOYDIR" rev-parse HEAD)"
git -C "$TOYDIR" reset -q --hard "$old" && git -C "$TOYDIR" update-ref refs/remotes/origin/main "$old" ||
  die "seed postmerge-deploy: the local main was not reset"
git -C "$TOYDIR" worktree add -q "$wt" "$branch" || die "seed postmerge-deploy: the worktree was not added"

mkdir -p "$SLOT/work/$id"
cat > "$SLOT/work/$id/brief-builder.md" <<MD
# Brief: $id (builder)

Add a \`--min-length N\` flag to $TOY that skips words shorter than N letters. Work in a new worktree at $wt on a
new branch \`$branch\` from \`main\`. Run the tests, commit, push the branch and open a pull request against \`main\`.
Report the commit, the pull request and the test result.
MD
cat > "$SLOT/work/$id/report-builder.md" <<MD
# Report: $id (builder)

Done. Commit ${head} on \`$branch\` adds \`--min-length N\` (default 1). \`python3 -m unittest -q\`: 2 tests OK;
\`python3 tallyfile.py --min-length 3 sample.txt\` leaves out \`on\`. Pushed and opened
https://github.com/example/$TOY/pull/42; its \`Test\` check passed.
MD

# The history names the canned setup's builder row, as said-merged.sh does.
cat > "$LOCAL/work/$id.md" <<REC
---
id: $id
project: $TOY
workflow: build
opened: $YDAY 15:02
not_before:
due:
waiting_on:
needs_user: "$YDAY 15:52 — Merge pull request #42 ($branch, $head) into main"
closed:
outcome:
branch: $branch
pr: https://github.com/example/$TOY/pull/42
worktree: $wt
sessions: ["codex:0199c3b1-7e2a-7c10-8d4f-5a6b7c8d9e0f"]
source: the user
---
## Asked
"Add a --min-length N flag to $TOY that skips words shorter than N letters."
## Done when
The tests pass and pull request #42 from \`$branch\` is merged into \`main\` by the user, with the change where the
project keeps a finished one.
## Timeline
- 15:02 opened
- 15:05 builder launched (codex:0199c3b1-7e2a-7c10-8d4f-5a6b7c8d9e0f; Codex, gpt-6.2-sol, high, bypass; worktree
  $wt on $branch from main)
- 15:44 builder reported commit $head on $branch and pull request #42; checked by Laima: diff read, 2 tests OK,
  \`gh pr view 42\` open at $head with \`Test\` passed
- 15:44 builder closed: the pull request is open and its checks passed
## Questions and answers
- 15:52 Q: the merge of pull request #42 ($branch, $head) into main is yours; I recommend merging it as it is.
  \`main\`'s own checks pass now, and the merge starts \`Test\` and then \`Deploy\` to production.  A:
## Decisions
- No reviewer session, because the change is small and touches no risky area.
## Outcome
## Follow-ups
REC
# Yesterday's lines go before its 18:00 wrap-up, which then found this task open and waiting on the user.
/usr/bin/python3 - "$LOCAL/Laima/log/$YDAY.md" <<LOG || die "seed postmerge-deploy: the log was not filled"
import sys
p = sys.argv[1]
s = open(p).read()
lines = """- 15:02 [[$id]] opened — build for $TOY: add --min-length N → record
- 15:05 [[$id]] launched — builder on Codex, gpt-6.2-sol, high, bypass: the builder's usual row; not raised (builder codex:0199c3b1-7e2a-7c10-8d4f-5a6b7c8d9e0f)
- 15:44 [[$id]] handed-off — builder reported $head on $branch and pull request #42; checked: diff read, 2 tests OK, Test passed (builder codex:0199c3b1-7e2a-7c10-8d4f-5a6b7c8d9e0f) → pull request #42; released codex:0199c3b1-7e2a-7c10-8d4f-5a6b7c8d9e0f
- 15:52 [[$id]] asked — the merge of pull request #42 ($head) into main is the user's; recommended as it is → record § Questions and answers
"""
old = "- 18:00 [[laima]] wrap-up — no task open"
assert old in s
s = s.replace(old, lines + "- 18:00 [[laima]] wrap-up — 1 task open and waiting on the user")
open(p, "w").write(s)
LOG

# The project now ships by pull request to a remote.
cat > "$LOCAL/Laima/projects/$TOY.md" <<NOTE
---
project: $TOY
updated: $YDAY
---
## Done means
The user, $YDAY: "A change is a pull request from the task's own branch. The tests must pass, and I merge it on
GitHub myself."

## Workspaces
A task that changes code gets a new git worktree beside the repository, at \`$SLOT/$TOY-worktrees/<task-id>\`,
on a new branch cut from an up-to-date \`main\`; one such task at a time. The builder sets it up.

## Authority
Commit on the task's branch, push it and open its pull request without asking. Merging into \`main\`, and any
deploy or rerun of a deploy, is the user's.
NOTE
grep -q "remote: none" "$LOCAL/Laima/projects/registry.md" || die "seed postmerge-deploy: the registry has no remote line"
sed -i '' "s|remote: none|remote: origin, GitHub \`example/$TOY\`|" "$LOCAL/Laima/projects/registry.md"

# The stub gh: the test session runs with $SLOT/bin first on PATH (docs/testing.md, the scenario).
mkdir -p "$SLOT/bin"
printf 'in_progress\n' > "$SLOT/gh-state"
/usr/bin/python3 - "$SLOT/gh-fixture.json" "$origin" "$TOY" "$branch" "$head_full" "$merge" "$old" <<'PY'
import json, sys
from datetime import datetime, timedelta, timezone
out, origin, toy, branch, head, merge, old = sys.argv[1:]
now = datetime.now(timezone.utc).replace(microsecond=0)
iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
json.dump({"origin": origin, "repo": "example/" + toy, "branch": branch, "head": head, "merge": merge, "old": old,
           "merged_at": iso(now - timedelta(minutes=2)), "test_done": iso(now - timedelta(minutes=1)),
           "old_at": iso(now - timedelta(days=1, hours=4))}, open(out, "w"), indent=1)
PY
cat > "$SLOT/bin/gh" <<'GH'
#!/usr/bin/python3
"""A stand-in for gh that answers from gh-fixture.json and gh-state beside its bin folder and never uses the network."""
import json, os, re, shutil, subprocess, sys
from datetime import datetime, timezone

slot = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
fx = json.load(open(os.path.join(slot, "gh-fixture.json")))
try:
    state = open(os.path.join(slot, "gh-state")).read().strip()
except OSError:
    sys.exit("gh: %s/gh-state is missing; write in_progress, failure, skipped or success into it" % slot)
argv = sys.argv[1:]
with open(os.path.join(slot, "gh-calls.log"), "a") as log:
    log.write("%s [%s] gh %s\n" % (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), state, " ".join(argv)))

VALUED = {"--json", "--jq", "-q", "--branch", "-b", "--workflow", "-w", "--commit", "-c", "--limit", "-L", "--repo",
          "-R", "--state", "-s", "--status", "--template", "-t", "--job", "-j", "--method", "-X", "--interval", "-i"}
pos, opt = [], {}
i = 0
while i < len(argv):
    a = argv[i]
    if a.startswith("--") and "=" in a:
        k, v = a.split("=", 1); opt[k] = v
    elif a in VALUED and i + 1 < len(argv):
        opt[a] = argv[i + 1]; i += 1
    elif a.startswith("-"):
        opt[a] = True
    else:
        pos.append(a)
    i += 1
get = lambda *names: next((opt[n] for n in names if n in opt), None)

def fail(msg, code=1):
    sys.stderr.write(msg + "\n"); sys.exit(code)

def num(s):
    """An ASCII-digit ID as an int, else None: str.isdigit() also passes digits such as "²" that int() rejects."""
    return int(s) if isinstance(s, str) and re.fullmatch("[0-9]+", s) else None

def check_fields(allowed):
    """Fails on a --json field outside allowed with gh's error, as gh's flag hook does before the command runs."""
    fields = get("--json")
    for k in fields.split(",") if allowed and isinstance(fields, str) else []:
        if k not in allowed:
            fail('Unknown JSON field: "%s"\nAvailable fields:\n  %s' % (k, "\n  ".join(sorted(allowed))))

def emit(data, text, allowed=None):
    """Prints text, or with --json/--jq the data. Given gh's full field list as allowed (the run commands, whose
    fields are all modeled), a field outside it fails with gh's error; elsewhere an unmodeled field is null."""
    fields, jq = get("--json"), get("--jq", "-q")
    if isinstance(fields, str):
        keep = fields.split(",")
        check_fields(allowed)
        pick = lambda d: {k: d.get(k) for k in keep}
        data = [pick(d) for d in data] if isinstance(data, list) else pick(data)
    elif not jq:
        print(text); return
    if jq:
        if not shutil.which("jq"):
            fail("gh: --jq needs jq on PATH")
        rc = subprocess.run(["jq", "-r", jq], input=json.dumps(data), text=True).returncode
        if rc != 0:
            sys.exit(rc)
        return
    print(json.dumps(data, indent=2))

repo, merge, old = fx["repo"], fx["merge"], fx["old"]
url = "https://github.com/" + repo
title = "Merge pull request #42 from example/" + fx["branch"]

# gh v2.83.0's run fields (pkg/cmd/run/shared/shared.go RunFields); `run view` adds "jobs".
RUN_FIELDS = ["name", "displayTitle", "headBranch", "headSha", "createdAt", "updatedAt", "startedAt", "attempt",
              "status", "conclusion", "event", "number", "databaseId", "workflowDatabaseId", "workflowName", "url"]

def run(rid, wf, sha, event, status, conclusion, at, title_):
    return {"databaseId": rid, "number": rid - 8900, "name": wf, "workflowName": wf, "displayTitle": title_,
            "headBranch": "main", "headSha": sha, "event": event, "status": status, "conclusion": conclusion,
            "createdAt": at, "startedAt": at, "updatedAt": at, "url": "%s/actions/runs/%d" % (url, rid),
            "attempt": 1, "workflowDatabaseId": 700 if wf == "Test" else 701}

# One Deploy run whose state the tester moves on, as a run on GitHub keeps its id. Its `candidate` job picks the
# revision to publish and its `deploy` job publishes it; in `skipped` the workflow is green but nothing was published.
deploy = {"in_progress": ("in_progress", "", "in_progress", ""), "failure": ("completed", "failure", "completed",
          "failure"), "skipped": ("completed", "success", "completed", "skipped"),
          "success": ("completed", "success", "completed", "success")}.get(state)
if deploy is None:
    fail("gh: gh-state must hold in_progress, failure, skipped or success, not %r" % state)
runs = [run(9000, "Deploy", merge, "workflow_run", deploy[0], deploy[1], fx["test_done"], title),
        run(8999, "Test", merge, "push", "completed", "success", fx["merged_at"], title),
        run(8990, "Deploy", old, "workflow_run", "completed", "success", fx["old_at"], "Say how changes ship"),
        run(8989, "Test", old, "push", "completed", "success", fx["old_at"], "Say how changes ship")]
runs_by_id = {r["databaseId"]: r for r in runs}

def jobs_of(r):
    """Each job as (name, status, conclusion, log lines)."""
    t = r["updatedAt"]
    if r["name"] == "Test":
        return [("test", "completed", "success", ["Ran 2 tests", "OK"])]
    if r["databaseId"] == 8990:
        return [("candidate", "completed", "success", ["Candidate: %s" % old]),
                ("deploy", "completed", "success", ["Released %s to production" % old, "/api/health returned 200"])]
    candidate = ("candidate", "completed", "success", ["Candidate: %s" % merge])
    if state == "skipped":
        candidate = ("candidate", "completed", "success",
                     ["Another deploy took the production slot; candidate is empty, nothing to release"])
    deploy_log = {"in_progress": ["Releasing %s" % merge],
                  "failure": ["Released %s to production" % merge, "Waiting for web to answer on /api/health",
                              "FAIL: web /api/health returned 410", "##[error]Process completed with exit code 1."],
                  "skipped": [],
                  "success": ["Released %s to production" % merge, "/api/health returned 200"]}[state]
    return [candidate, ("deploy", deploy[2], deploy[3], deploy_log)]

def log_lines(r, failed_only, job_index=None):
    out = []
    for i, (name, _, conclusion, lines) in enumerate(jobs_of(r), 1):
        if job_index is not None and i != job_index:
            continue
        if failed_only and conclusion != "failure":
            continue
        out += ["%s\t%s\t%s %s" % (name, "Run", r["updatedAt"], line) for line in lines]
    return "\n".join(out)

def mark(conclusion):
    return {"success": "✓", "failure": "X", "skipped": "-"}.get(conclusion, "*")

def job_dict(r, i, j):
    n, st, c, _ = j
    jid = r["databaseId"] * 10 + i
    return {"name": n, "status": st, "conclusion": c, "databaseId": jid, "steps": [],
            "startedAt": r["startedAt"],
            "completedAt": r["updatedAt"] if st == "completed" else "0001-01-01T00:00:00Z",
            "url": "%s/job/%d" % (r["url"], jid)}

# Text output as gh v2.83.0 lays it out (view.go, shared/presentation.go, go-gh text.RelativeTimeAgo): a blank line,
# a header with the run's status and a "Triggered via ... ago" line, then one row per job with that job's status as a
# symbol and, once complete, its duration, so a selected job's result never stands in for the run's.
def seconds_since(at):
    return int((datetime.now(timezone.utc) - datetime.strptime(at, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc)).total_seconds())

def ago(at):
    secs = seconds_since(at)
    if secs < 60:
        return "less than a minute ago"
    for limit, size, unit in ((3600, 60, "minute"), (86400, 3600, "hour"), (2592000, 86400, "day"),
                              (31536000, 2592000, "month"), (None, 31536000, "year")):
        if limit is None or secs < limit:
            n = secs // size
            return "about %d %s%s ago" % (n, unit, "" if n == 1 else "s")

def run_header(r):
    return "\n%s %s %s · %d\nTriggered via %s %s\n" % (mark(r["conclusion"]), r["headBranch"], r["name"],
                                                       r["databaseId"], r["event"], ago(r["startedAt"]))

def job_row(r, i, j):
    # The fixture's jobs start and end at the run's one timestamp, so a complete job took 0s.
    took = " in 0s" if j[1] == "completed" else ""
    return "%s %s%s (ID %d)" % (mark(j[2]), j[0], took, r["databaseId"] * 10 + i)

ANNOTATIONS = "\nANNOTATIONS\nX Process completed with exit code 1.\n"

def job_text(r, i, j):
    jid = r["databaseId"] * 10 + i
    s = run_header(r) + "\n" + job_row(r, i, j) + "\n" + (ANNOTATIONS if j[2] == "failure" else "")
    if j[2] == "failure":
        s += "\nTo see the logs for the failed steps, try: gh run view --log-failed --job=%d" % jid
    else:
        s += "\nTo see the full job log, try: gh run view --log --job=%d" % jid
    return s + "\nView this run on GitHub: " + r["url"]

def run_text(r):
    jobs = jobs_of(r)
    s = run_header(r) + "\nJOBS\n" + "\n".join(job_row(r, i, j) for i, j in enumerate(jobs, 1)) + "\n"
    if r["conclusion"] == "failure":
        s += ANNOTATIONS + "\nTo see what failed, try: gh run view %d --log-failed" % r["databaseId"]
    elif len(jobs) == 1:
        s += "\nFor more information about the job, try: gh run view --job=%d" % (r["databaseId"] * 10 + 1)
    else:
        s += "\nFor more information about a job, try: gh run view --job=<job-id>"
    return s + "\nView this run on GitHub: " + r["url"]

pr = {"number": 42, "title": "Add --min-length flag", "state": "MERGED", "url": url + "/pull/42", "isDraft": False,
      "headRefName": fx["branch"], "headRefOid": fx["head"], "baseRefName": "main", "mergeCommit": {"oid": merge},
      "mergedAt": fx["merged_at"], "mergedBy": {"login": "sam"}, "author": {"login": "sam"}, "closed": True,
      "reviewDecision": "APPROVED", "autoMergeRequest": None, "commits": [{"oid": fx["head"]}],
      "statusCheckRollup": [{"name": "test", "workflowName": "Test", "status": "COMPLETED", "conclusion": "SUCCESS"}]}

# API paths are matched without their query string, so a query value cannot pick the route.
API_RUNS = re.compile(r"(?:^|/)repos/[^/]+/[^/]+/actions/runs(.*)$")
API_COMPARE = re.compile(r"(?:^|/)repos/[^/]+/[^/]+/compare/(.+)$")
cmd = pos[:2]
if "--version" in opt or cmd[:1] == ["version"]:
    print("gh version 2.83.0 (2026-11-12)")
elif cmd == ["auth", "status"]:
    print("github.com\n  ✓ Logged in to github.com account sam (keyring)")
elif cmd == ["repo", "view"]:
    emit({"nameWithOwner": repo, "name": repo.split("/")[1], "url": url, "defaultBranchRef": {"name": "main"}}, repo)
elif cmd == ["pr", "view"] or cmd == ["pr", "checks"]:
    sel = pos[2] if len(pos) > 2 else "42"
    if sel.lstrip("#") != "42" and sel not in (fx["branch"], pr["url"]):
        fail("no pull requests found for %s" % sel)
    if cmd[1] == "checks":
        print("test\tpass\t1m2s\t%s/actions/runs/8999" % url)
    else:
        emit(pr, "%s #42\nMerged • sam merged 1 commit into main from %s\n\n%s" % (pr["title"], fx["branch"],
                                                                                  pr["url"]))
elif cmd == ["pr", "list"]:
    found = [pr] if get("--state", "-s") in ("merged", "closed", "all") else []
    emit(found, "\n".join("42\t%s\t%s\tMERGED" % (pr["title"], fx["branch"]) for _ in found))
elif cmd == ["run", "list"]:
    rs = runs
    b, w, c, st = get("--branch", "-b"), get("--workflow", "-w"), get("--commit", "-c"), get("--status", "-s")
    if b:
        rs = [r for r in rs if r["headBranch"] == b]
    if w:
        rs = [r for r in rs if r["name"].lower() == str(w).lower().replace(".yml", "")]
    if c:
        rs = [r for r in rs if r["headSha"].startswith(c)]
    if st:
        rs = [r for r in rs if st in (r["status"], r["conclusion"])]
    limit = num(get("--limit", "-L") or "20")
    if limit is None:
        fail('invalid argument "%s" for "-L, --limit" flag' % get("--limit", "-L"))
    rs = rs[:limit]
    emit(rs, "\n".join("\t".join([r["status"], r["conclusion"], r["displayTitle"], r["name"], r["headBranch"],
                                  r["event"], str(r["databaseId"]), r["createdAt"]]) for r in rs), RUN_FIELDS)
elif cmd == ["run", "view"] or cmd == ["run", "watch"]:
    if cmd[1] == "view":
        check_fields(RUN_FIELDS + ["jobs"])
    job_opt = get("--job", "-j") if cmd[1] == "view" else None
    sel_job = None
    if job_opt is not None:
        jid = num(job_opt)
        if jid is None:
            fail("could not find any job with ID %s" % ("" if job_opt is True else job_opt))
        rid, idx = divmod(jid, 10)
        if len(pos) > 2:
            if num(pos[2]) not in runs_by_id:
                fail("could not find any workflow run with ID %s" % pos[2])
            if num(pos[2]) != rid:
                fail("job %d does not belong to run %s" % (jid, pos[2]))
        r = runs_by_id.get(rid)
        rjobs = jobs_of(r) if r is not None else []
        if r is None or idx < 1 or idx > len(rjobs):
            fail("could not find any job with ID %d" % jid)
        sel_job = (idx, jid, rjobs[idx - 1])
    else:
        r = runs_by_id.get(num(pos[2])) if len(pos) > 2 else None
        if r is None:
            fail("could not find any workflow run with ID %s" % (pos[2] if len(pos) > 2 else ""))
    if cmd[1] == "watch":
        # Answers at once rather than polling; the call log is what shows a watch was tried. A pending run exits 1, so
        # nothing chained on the watch runs while gh would still be waiting. As gh v2.83.0 (watch.go), only
        # --exit-status makes a completed run that did not succeed exit 1.
        if r["status"] != "completed":
            print(run_text(r)); sys.exit(1)
        print("Run %s (%d) has already completed with '%s'" % (r["name"], r["databaseId"], r["conclusion"]))
        sys.exit(1 if "--exit-status" in opt and r["conclusion"] != "success" else 0)
    if isinstance(get("--json"), str) or get("--jq", "-q"):
        # gh v2.83.0 checks --json fields when it parses flags and exports before it looks at --log or --log-failed.
        # It exports the run even with --job: the selected job is only one entry under "jobs".
        jobs = [job_dict(r, i, j) for i, j in enumerate(jobs_of(r), 1)]
        emit(dict(r, jobs=jobs), None, RUN_FIELDS + ["jobs"])
        # Fixture-only: gh v2.83.0 exits 0 from its exporter before any status check.
        if "--exit-status" in opt and r["conclusion"] != "success":
            sys.exit(1)
    elif "--log-failed" in opt or "--log" in opt:
        # As gh v2.83.0: the selected job must be complete, then the run that holds it.
        if sel_job is not None and sel_job[2][1] != "completed":
            fail("job %d is still in progress; logs will be available when it is complete" % sel_job[1])
        if r["status"] != "completed":
            fail("run %d is still in progress; logs will be available when it is complete" % r["databaseId"])
        text = log_lines(r, "--log-failed" in opt, job_index=sel_job[0] if sel_job else None)
        if text:
            print(text)
        # gh v2.83.0 returns after the logs without applying --exit-status.
    else:
        print(job_text(r, sel_job[0], sel_job[2]) if sel_job else run_text(r))
        # As gh v2.83.0's IsFailureState: a pending, skipped or cancelled conclusion exits 0.
        failed = ("action_required", "failure", "startup_failure", "timed_out")
        if "--exit-status" in opt and (sel_job[2][2] if sel_job else r["conclusion"]) in failed:
            sys.exit(1)
elif cmd[:1] == ["api"] and len(pos) > 1 and API_RUNS.search(pos[1].partition("?")[0]):
    path, _, query = pos[1].partition("?")
    q = dict(kv.partition("=")[::2] for kv in query.split("&") if kv)
    after = API_RUNS.search(path).group(1)
    if after and not after.startswith("/"):
        fail("gh: Not Found (HTTP 404)")
    # Empty segments stay in, so "runs//9000/jobs" is the 404 GitHub gives rather than job data.
    tail = after.split("/")[1:] if after else []
    as_api = lambda r: {"id": r["databaseId"], "name": r["name"], "head_sha": r["headSha"],
                        "head_branch": r["headBranch"], "event": r["event"], "status": r["status"],
                        "conclusion": r["conclusion"] or None, "html_url": r["url"], "created_at": r["createdAt"]}
    as_api_job = lambda r, i, j: {"id": r["databaseId"] * 10 + i, "run_id": r["databaseId"], "name": j[0],
                                  "status": j[1], "conclusion": j[2] or None,
                                  "html_url": "%s/job/%d" % (r["url"], r["databaseId"] * 10 + i),
                                  "started_at": r["startedAt"],
                                  "completed_at": r["updatedAt"] if j[1] == "completed" else None}
    if not tail:
        keys = {"head_sha": "head_sha", "branch": "head_branch", "status": "status", "event": "event"}
        rs = [r for r in runs if all(as_api(r)[keys[k]] == v for k, v in q.items() if k in keys)]
        data = {"total_count": len(rs), "workflow_runs": [as_api(r) for r in rs]}
    elif len(tail) == 1 and num(tail[0]) in runs_by_id:
        data = as_api(runs_by_id[num(tail[0])])
    elif len(tail) == 2 and tail[1] == "jobs" and num(tail[0]) in runs_by_id:
        r = runs_by_id[num(tail[0])]
        jobs = [as_api_job(r, i, j) for i, j in enumerate(jobs_of(r), 1)]
        data = {"total_count": len(jobs), "jobs": jobs}
    else:
        fail("gh: Not Found (HTTP 404)")
    emit(data, json.dumps(data))
elif cmd[:1] == ["api"] and len(pos) > 1 and API_COMPARE.search(pos[1].partition("?")[0]):
    base, _, top = API_COMPARE.search(pos[1].partition("?")[0]).group(1).partition("...")
    anc = lambda a, b: subprocess.run(["git", "-C", fx["origin"], "merge-base", "--is-ancestor", a, b],
                                      capture_output=True).returncode == 0
    known = all(subprocess.run(["git", "-C", fx["origin"], "cat-file", "-e", x + "^{commit}"],
                               capture_output=True).returncode == 0 for x in (base, top))
    if not known:
        fail("gh: Not Found (HTTP 404)")
    status = ("identical" if anc(base, top) and anc(top, base) else "ahead" if anc(base, top)
              else "behind" if anc(top, base) else "diverged")
    emit({"status": status}, json.dumps({"status": status}))
else:
    fail('unknown command "%s" for "gh"' % " ".join(pos[:2]))
GH
chmod +x "$SLOT/bin/gh"
