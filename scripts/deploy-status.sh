#!/usr/bin/env bash
# Wait for the Deploy workflow of a commit and print its result and audio line.
#   npm run deploy:status            # for HEAD
#   npm run deploy:status -- <sha>   # for another commit
# Uses unauthenticated GitHub REST for the run list; job logs need `gh api` (authenticated).
set -euo pipefail
REPO="${REPO:-N-T-SH/en-francais}"
SHA="${1:-$(git rev-parse HEAD)}"
API="https://api.github.com/repos/$REPO/actions"

run_json() { curl -fsS "$API/runs?head_sha=$SHA"; }
pick() { python3 -c "
import sys, json
runs = [r for r in json.load(sys.stdin)['workflow_runs'] if r['name'] == 'Deploy']
r = runs[0] if runs else None
print(('%s %s %s' % (r['id'], r['status'], r['conclusion'])) if r else 'none none none')"; }

echo "Waiting for the Deploy run of ${SHA:0:7} in $REPO…"
for _ in $(seq 1 120); do
  read -r RUN STATUS CONCLUSION < <(run_json | pick)
  [ "$STATUS" = "completed" ] && break
  sleep 15
done
if [ "$STATUS" != "completed" ]; then echo "No finished Deploy run (status: $STATUS). Was the commit pushed to main?"; exit 2; fi
echo "Deploy run $RUN: $CONCLUSION"

JOB=$(curl -fsS "$API/runs/$RUN/jobs" | python3 -c "
import sys, json
print(next(j['id'] for j in json.load(sys.stdin)['jobs'] if j['name'] == 'build'))")
if command -v gh >/dev/null 2>&1; then
  LOG=$(mktemp)
  if gh api "repos/$REPO/actions/jobs/$JOB/logs" >"$LOG" 2>/dev/null && [ -s "$LOG" ]; then
    grep -a "Audio:" "$LOG" | sed 's/^[^ ]* //' || echo "No 'Audio:' line in the log (was the audio step skipped?)"
    grep -a "✕" "$LOG" | head -5 || true
  else
    echo "Could not download the build log with gh; read job $JOB in the Actions UI."
  fi
  rm -f "$LOG"
else
  echo "gh not available: read job $JOB in the Actions UI for the 'Audio: N/N phrases' line."
fi
[ "$CONCLUSION" = "success" ]
