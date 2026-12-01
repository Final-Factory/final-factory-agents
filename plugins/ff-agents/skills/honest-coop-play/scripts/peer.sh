#!/bin/bash
# usage: peer.sh <host|m3|beast> METHOD ROUTE [JSON]
# Drives ONE peer's own player through its agent channel. The body travels on stdin, so no JSON
# quoting survives an ssh hop (BEAST's `bash -lc` cannot carry pipes). Needs ahttp.py deployed at
# $E/ahttp.py (M5, M3) and on BEAST at $FF_BEAST_AHTTP (a sandbox path such as
# F:/ffsb/<name>/Builds/<leg>/ahttp.py; legacy default C:\Users\rydin\ff-worker\ahttp.py), and the player pids in
# $E/peer-pid-{host,m3,beast} (write them after launch).
#
# w7344 (2026-11-30): a worker's ssh is refused (FF Factory sets FF_WORKER_SSH=refuse in worker
# sessions), so the m3 and beast cases below cannot run from a worker; only `host` (local) still works.
# Route instead: the play agent for M3 or BEAST runs as a worker ON that machine (mcp__machine__request_pair
# for the host + client pair) and drives its own peer locally:
#   printf '%s' "$body" | python3 $E/ahttp.py <its player pid> METHOD ROUTE
# Files (reports, saves, shots) move with mcp__machine__publish_attachment + fetch_attachment; the paired
# workers talk with mcp__machine__message_pair. The ops worker keeps ssh and may still use this script.
set -u
if [ "${FF_WORKER_SSH:-}" = "refuse" ] && [ "${1:-}" != "host" ]; then
  echo "peer.sh: '${1:-}' is reached over ssh, and a worker's ssh is refused (w7344)." >&2
  echo "Run the play agent on that machine (mcp__machine__request_pair) and call ahttp.py there:" >&2
  echo "  printf '%s' \"\$body\" | python3 \$E/ahttp.py <pid> METHOD ROUTE" >&2
  echo "Move files with mcp__machine__publish_attachment + fetch_attachment; talk with message_pair." >&2
  echo "Or hand the step up to your orchestrator for the ops worker." >&2
  exit 3
fi
E=${FF_COOP_LAB:-/Users/benryding/nevergames/ff-audit-artifacts/074-20260921}
peer=$1; method=$2; route=$3; body=${4:-}
case "$peer" in
  host)  printf '%s' "$body" | python3 "$E/ahttp.py" "$(cat "$E/peer-pid-host")" "$method" "$route" ;;
  m3)    printf '%s' "$body" | ssh -o ConnectTimeout=10 m3 "python3 $E/ahttp.py $(cat "$E/peer-pid-m3") $method $route" ;;
  beast) printf '%s' "$body" | ssh -o ConnectTimeout=10 -o Hostname=10.0.0.158 beast "python ${FF_BEAST_AHTTP:-C:\\Users\\rydin\\ff-worker\\ahttp.py} $(cat "$E/peer-pid-beast") $method $route" ;;
  *) echo "unknown peer $peer (host|m3|beast)"; exit 2 ;;
esac
