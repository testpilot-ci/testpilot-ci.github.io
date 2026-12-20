#!/usr/bin/env python3
"""Checks how release.sh reads a release's files from GitHub, with a curl
of its own in place of the real one, and that the publish workflow gives
the build a token and stops it without the list.

    ./release_test.py

GitHub once refused the list to the runner, which asked without a token,
and the download page went out with no sizes and without the sentence that
the newest release has unsigned Windows programs.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
failed = 0


def run(answer, token=None):
    """Runs release.sh v1.1.0 with a curl that gives answer, or fails as
    GitHub's refusal does when answer is None. Returns its exit code, what it
    printed and said, and the arguments curl got."""
    with tempfile.TemporaryDirectory() as tmp:
        curl, args = Path(tmp, "curl"), Path(tmp, "args")
        if answer is None:
            body = 'echo "curl: (22) The requested URL returned error: 403" >&2; exit 22'
        else:
            Path(tmp, "answer").write_text(answer)
            body = f'cat "{tmp}/answer"'
        curl.write_text(f'#!/usr/bin/env bash\nprintf "%s\\n" "$@" > "{args}"\n{body}\n')
        curl.chmod(0o755)
        env = {k: v for k, v in os.environ.items() if k != "GH_TOKEN"}
        env["PATH"] = f"{tmp}:{env['PATH']}"
        if token:
            env["GH_TOKEN"] = token
        p = subprocess.run([here / "release.sh", "v1.1.0"], env=env, capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr, args.read_text() if args.exists() else ""


def check(name, ok):
    global failed
    if not ok:
        failed += 1
        print(f"failed: {name}")


release = json.dumps({"assets": [{"name": "testpilot-windows-amd64.zip", "size": 4100000},
                                 {"name": "windows-unsigned.txt", "size": 120}]})

code, out, said, args = run(release)
check("a release's files are printed with their sizes",
      code == 0 and out == "testpilot-windows-amd64.zip 4.1 MB\nwindows-unsigned.txt 0.0 MB\n")
check("the release asked for is the one named", args.endswith("/releases/tags/v1.1.0\n"))
check("no token is sent where there is none", "Authorization" not in args)

code, out, said, args = run(release, token="t0ken")
check("GH_TOKEN is sent", "Authorization: Bearer t0ken\n" in args)

code, out, said, args = run(None)
check("a refusal fails and says so",
      code != 0 and out == "" and "GitHub gave no list of the files of v1.1.0" in said)

code, out, said, args = run('{"message": "API rate limit exceeded"}')
check("an answer without files fails and says so",
      code != 0 and out == "" and "lists no files" in said)

flow = (here / ".github/workflows/pages.yml").read_text()
step = flow[flow.index("- run: ./build.sh"):].split("\n      - ")[0]
check("the publish workflow's build has a token", "GH_TOKEN: ${{ github.token }}" in step)
check("the publish workflow's build stops without the list", "NEED_RELEASE: yes" in step)
build = (here / "build.sh").read_text()
check("build.sh reads the release by release.sh", 'sizes=$(./release.sh "v$latest")' in build)
check("build.sh stops with NEED_RELEASE and no list",
      '[ -n "$sizes" ] || [ -z "${NEED_RELEASE-}" ] || { echo' in build)

if failed:
    sys.exit(f"{failed} checks failed")
print("10 checks passed")
