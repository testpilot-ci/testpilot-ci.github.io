#!/bin/sh
# Asks the live site for its main pages the way a browser does, and fails when
# one comes back empty or not at all. On December 13, 2026 GitHub Pages
# answered 200 with nothing in it after a publish, to every request that
# allowed gzip, which every browser's does. A publish takes a moment to reach
# everywhere, so this asks for up to two minutes before it gives up.
#   ./live.sh [https://testpilot.ci]
site=${1:-https://testpilot.ci}
for try in $(seq 1 "${TRIES:-12}"); do
  bad=
  for page in / /docs.html /es/ /style.css /theme.js /copy.js /key.gpg; do
    # The question mark and what follows make GitHub fetch the page anew.
    body=$(curl -fsS --compressed --max-time 20 -H 'Accept-Encoding: gzip' "$site$page?live=$(date +%s)$try") || body=
    [ -n "$body" ] || bad="$bad $page"
  done
  [ -z "$bad" ] && exit 0
  sleep "${PAUSE:-10}"
done
echo "empty or missing at $site:$bad" >&2
exit 1
