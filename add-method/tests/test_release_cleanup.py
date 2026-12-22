"""Release cleanup (task release-cleanup): no stale root files, no dangling relative links."""
import pathlib
import re
import subprocess
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[2]
GONE = ("ADD-next-enhancement-plan.md", "ADD-enhancement-proof.md",
        "add-task-growth-wheel.png", "add-milestone-task-lifecycle.png")
ARCHIVED = ("blog-fast-waste-add-fixes-ai-era-sdlc.md", "case-study-ai-proxy-add-in-production.md")
SKIP = ("archive/", "benchmark/runs", "add-method/personas-teacher/",
        "add-method/src/add_method/_bundled/personas-teacher/")


def test_root_carries_no_stale_files():
    for name in GONE + ARCHIVED:
        assert not (ROOT / name).exists(), f"{name} is still at the root"
    for name in ARCHIVED:
        assert (ROOT / "archive" / "drafts-3x" / name).is_file(), f"{name} was deleted, not archived"


def test_relative_links_resolve():
    files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.md"], capture_output=True,
                           text=True).stdout.split()
    bad = []
    for f in files:
        if f.startswith(SKIP) or not (ROOT / f).exists():
            continue
        text = re.sub(r"```.*?```", "", (ROOT / f).read_text(errors="replace"), flags=re.S)
        for m in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
            url = m.group(1)
            if re.match(r"^[a-z]+:|^#", url):
                continue
            path = urllib.parse.unquote(url.split("#")[0])
            if path and not (ROOT / f).parent.joinpath(path).exists():
                bad.append(f"{f} → {url}")
    assert not bad, "dangling relative links:\n" + "\n".join(bad)
