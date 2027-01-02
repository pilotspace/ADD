"""The hard pilot is only worth running if its hidden tests can tell a good build from a bad one."""
import json
import os
import pathlib
import subprocess
import sys

import pytest

HARD = pathlib.Path(__file__).resolve().parents[1] / "hard"
TASKS = ("ledger", "share")


def hidden(task, app_dir, mutant=""):
    env = {**os.environ, "BENCH_WORKSPACE": str(app_dir), "MUTANT": mutant}
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=no", str(HARD / task / "hidden.py")],
        env=env, capture_output=True, text=True, timeout=600)


def build(tmp_path, task):
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "__init__.py").write_text("")
    (tmp_path / "app" / "__main__.py").write_text((HARD / task / "reference.py").read_text())
    return tmp_path


def mutants(task):
    return json.loads((HARD / task / "mutants.json").read_text())


@pytest.mark.parametrize("task", TASKS)
def test_reference_app_passes_every_hidden_test(task, tmp_path):
    run = hidden(task, build(tmp_path, task))
    assert run.returncode == 0, run.stdout


@pytest.mark.parametrize("task", TASKS)
def test_every_planted_flaw_is_caught(task, tmp_path):
    app = build(tmp_path, task)
    assert len(mutants(task)) >= 8
    source = (HARD / task / "reference.py").read_text()
    survivors = [m for m in mutants(task) if f'"{m}"' not in source or hidden(task, app, m).returncode != 1]
    assert survivors == []


def test_runner_scores_a_scripted_agent_end_to_end(tmp_path):
    agent = tmp_path / "agent.py"
    agent.write_text(
        "import pathlib, json, sys\n"
        f"hard = pathlib.Path({str(HARD)!r})\n"
        "task = 'ledger' if 'ledger' in sys.argv[-1].lower() else 'share'\n"
        "pathlib.Path('app').mkdir()\n"
        "pathlib.Path('app/__init__.py').write_text('')\n"
        "pathlib.Path('app/__main__.py').write_text((hard / task / 'reference.py').read_text())\n"
        "print(json.dumps({'type': 'result', 'total_cost_usd': 0.5, 'num_turns': 3,"
        " 'usage': {'input_tokens': 10, 'output_tokens': 5}}))\n")
    out = tmp_path / "out"
    run = subprocess.run(
        [sys.executable, str(HARD / "run.py"), "--arm", "a=HEAD", "--arm", "b=HEAD", "--reps", "1",
         "--out", str(out), "--agent-cmd", sys.executable, str(agent)],
        capture_output=True, text=True, timeout=900)
    assert run.returncode == 0, run.stdout + run.stderr
    rows = json.loads((out / "results.json").read_text())
    assert len(rows) == 4
    assert all(r["failed"] == [] and r["passed"] > 0 and r["cost_usd"] == 0.5 and r["tokens"] == 15 for r in rows)


def test_real_agent_is_refused_without_the_flag(tmp_path):
    run = subprocess.run([sys.executable, str(HARD / "run.py"), "--out", str(tmp_path / "o")],
                         capture_output=True, text=True, timeout=60)
    assert run.returncode == 2 and "--allow-unattended" in run.stderr
    assert not (tmp_path / "o").exists()
