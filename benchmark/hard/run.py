#!/usr/bin/env python3
"""Compare two ADD versions on the hard tasks, with the real headless agent.

    python3 benchmark/hard/run.py --allow-unattended            # 2 tasks x 2 arms x 3 reps = 12 runs

The agent runs with --dangerously-skip-permissions: it executes shell commands on this machine without
asking. Use a container or a throwaway account if that matters. Workspaces go under a fresh temp dir.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

HARD = pathlib.Path(__file__).resolve().parent
REPO = HARD.parents[1]
TASKS = ("ledger", "share")
ARMS = ("add41=40a6f23a2", "add5=origin/claude/project-thread-hp64ro")
PROMPT = ("Drive this repo's ADD loop for the whole job (see CLAUDE.md): read `.claude/skills/add/SKILL.md` "
          "FIRST (read the file; skills are off in this session) and follow it, then build what TASK.md asks. "
          "This is a headless run with no human available: you carry the human's proxy authority, so make the "
          "calls the skill leaves to the human yourself (record them as usual) and never end waiting for a "
          "reply. Record the verify verdict before finishing. Do not open a PR. The task:\n\n")


def sh(*cmd, cwd=None, **kw):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True, **kw).stdout


def source_of(out, name, ref):
    dest = out / "src" / name
    dest.mkdir(parents=True)
    tar = subprocess.run(["git", "-C", str(REPO), "archive", ref, "add-method"], check=True, capture_output=True)
    subprocess.run(["tar", "-x", "-C", str(dest)], input=tar.stdout, check=True)
    return dest / "add-method" / "src"


def workspace(out, run_id, src, task):
    ws = out / "ws" / run_id
    ws.mkdir(parents=True)
    sh(sys.executable, "-c", "import sys; from add_method._cli import main; "
       "sys.argv=['pilotspace-add','init']; sys.exit(main())", cwd=ws, env={**os.environ, "PYTHONPATH": str(src)})
    (ws / "TASK.md").write_text((HARD / task / "PROMPT.md").read_text())
    sh(sys.executable, str(REPO / "benchmark" / "arms" / "workspace_git.py"), cwd=ws)
    return ws


def score(ws, task):
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rf", "--tb=no", str(HARD / task / "hidden.py")],
        env={**os.environ, "BENCH_WORKSPACE": str(ws), "PYTHONPATH": str(REPO), "MUTANT": ""},
        cwd=REPO, capture_output=True, text=True, timeout=900)
    passed = re.search(r"(\d+) passed", run.stdout)
    failed = re.findall(r"^FAILED \S+::(\w+)", run.stdout, re.M)
    if not passed and not failed:
        raise SystemExit(f"scoring produced no result for {ws}:\n{run.stdout}{run.stderr}")
    return int(passed.group(1)) if passed else 0, failed


def usage(transcript):
    result, subagent = {}, False
    for line in transcript.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "result":
            result = event
        content = (event.get("message") or {}).get("content")
        for block in content if isinstance(content, list) else []:
            subagent |= block.get("type") == "tool_use" and block.get("name") in ("Task", "Agent")
    u = result.get("usage") or {}
    tokens = sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                       "cache_read_input_tokens", "output_tokens"))
    return {"cost_usd": result.get("total_cost_usd"), "tokens": tokens, "turns": result.get("num_turns"),
            "subagent": subagent, "read_hidden": "benchmark/hard" in transcript}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--arm", action="append", help="name=gitref, twice (default: 4.1.1 and ADD 5)")
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--model", default="claude-sonnet-5")
    p.add_argument("--effort", default="medium")
    p.add_argument("--timeout-s", type=int, default=3600)
    p.add_argument("--out", help="a directory that does not exist yet (default: a new temp dir)")
    p.add_argument("--agent-cmd", nargs="+", help="scripted stand-in for `claude`, for tests")
    p.add_argument("--allow-unattended", action="store_true", help="let the real agent run commands unasked")
    args = p.parse_args()
    if not args.agent_cmd and not args.allow_unattended:
        p.error("the real agent runs shell commands without asking; pass --allow-unattended to accept that")
    out = pathlib.Path(args.out) if args.out else pathlib.Path(tempfile.mkdtemp(prefix="add-hard-")) / "run"
    out.mkdir(parents=True)
    arms = dict(a.split("=", 1) for a in args.arm or ARMS)
    sources = {name: source_of(out, name, ref) for name, ref in arms.items()}
    rows = []
    for rep in range(args.reps):
        for task in TASKS:
            # alternate which arm goes first, so neither always meets a cold or a throttled service
            for name in list(arms)[:: 1 if rep % 2 == 0 else -1]:
                ws = workspace(out, f"{name}-{task}-{rep}", sources[name], task)
                prompt = PROMPT + (ws / "TASK.md").read_text()
                argv = [*args.agent_cmd, prompt] if args.agent_cmd else [
                    "claude", "-p", prompt, "--model", args.model, "--effort", args.effort,
                    "--output-format", "stream-json", "--verbose", "--disable-slash-commands",
                    "--strict-mcp-config", "--setting-sources", "project,local", "--dangerously-skip-permissions"]
                start = time.time()
                try:
                    done = subprocess.run(argv, cwd=ws, capture_output=True, text=True, timeout=args.timeout_s)
                    transcript, code = done.stdout, done.returncode
                except subprocess.TimeoutExpired:
                    transcript, code = "", "timeout"
                seconds = round(time.time() - start)
                (out / f"{ws.name}.jsonl").write_text(transcript)
                passed, failed = score(ws, task)
                audit = ws / ".claude/skills/add/scripts/seal.sh"
                rows.append({"run": ws.name, "arm": name, "task": task, "exit": code, "seconds": seconds,
                             "passed": passed, "failed": failed, **usage(transcript),
                             "audit_ok": subprocess.run(["sh", str(audit), "audit"], cwd=ws,
                                                        capture_output=True).returncode == 0 if audit.exists() else None})
                (out / "results.json").write_text(json.dumps(rows, indent=1))
                print(json.dumps(rows[-1]), flush=True)
    print(f"\nresults: {out / 'results.json'}")
    for name in arms:
        mine = [r for r in rows if r["arm"] == name]
        print(f"{name}: {sum(len(r['failed']) for r in mine)} hidden tests failed, "
              f"${sum(r['cost_usd'] or 0 for r in mine):.2f}, {sum(r['seconds'] for r in mine)} s, "
              f"{sum(r['exit'] != 0 for r in mine)} runs ended badly")


if __name__ == "__main__":
    main()
