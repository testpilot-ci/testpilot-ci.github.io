#!/usr/bin/env bash
# Prints each file of a release of Testpilot with its size, as GitHub gives
# them, one "name 4.1 MB" to a line. It asks with GH_TOKEN where there is
# one, as GitHub refuses many asks without it from a shared address, such
# as a runner's. It fails, saying why, when GitHub gives no list.
#   ./release.sh v1.1.0
set -euo pipefail
tag=${1:?usage: release.sh TAG, as v1.1.0}
auth=()
[ -z "${GH_TOKEN-}" ] || auth=(-H "Authorization: Bearer $GH_TOKEN")
json=$(curl -fsS --max-time 20 --retry 2 "${auth[@]}" "https://api.github.com/repos/testpilot-ci/testpilot/releases/tags/$tag") ||
  { echo "GitHub gave no list of the files of $tag" >&2; exit 1; }
python3 -c 'import json, sys; [print(a["name"], "%.1f MB" % (a["size"] / 1e6)) for a in json.load(sys.stdin)["assets"]]' <<<"$json" ||
  { echo "GitHub's answer for $tag lists no files" >&2; exit 1; }
