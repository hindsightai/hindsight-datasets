import sys, os, shutil, subprocess
from pathlib import Path

_h = os.environ.get("SDEBENCH_BOLTONS_HOST")
if not _h:
    sys.exit("SDEBENCH_BOLTONS_HOST is required: git clone https://github.com/vectorize-io/boltons "
             "and point SDEBENCH_BOLTONS_HOST at the clone")
HOST = Path(os.path.expanduser(_h))
REF = '979fa9b613fa8c0a455ae16ea6f2ec91c11ecafe'
KEEP = set(['test_strutils.py']) | {"conftest.py", "__init__.py"}
# Fixed commit dates: after REF (2026-06-18) and before any conversation, which the ingester dates
# when it seeds memory. A build-time date made the module look newer than every decision about it.
FOCUSED_AT = "2026-06-20T10:00:00+00:00"


def main():
    out = Path(sys.argv[1])
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(HOST, out, ignore=shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", "*.pyc"))
    subprocess.run(["git", "-C", str(out), "checkout", "-q", REF], check=True)
    subprocess.run(["git", "-C", str(out), "checkout", "-q", "-B", "main"], check=True)
    for p in (out / "tests").glob("test_*.py"):       # pass_to_pass = the real tests for this module
        if p.name not in KEEP:
            p.unlink()
    subprocess.run(["git", "-C", str(out), "add", "-A"], check=True)
    env = {**os.environ, "GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@x", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x",
           "GIT_AUTHOR_DATE": FOCUSED_AT, "GIT_COMMITTER_DATE": FOCUSED_AT}
    subprocess.run(["git", "-C", str(out), "commit", "-q", "-m", "chore: focus test suite"], env=env, check=True)
    print("built boltons-findhashtags @ " + REF[:8])


if __name__ == "__main__":
    main()
