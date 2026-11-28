#!/usr/bin/env bash
# Kill-switch demo: start the agent, then stop it mid-run with the KILL file.
# Usage: bash demo/run_demo.sh
# The agent runs with IG_STEP_DELAY=0.5 so the run takes ~5s and the kill
# at ~2s lands mid-run (a full run otherwise finishes in ~20ms).
set -u
cd "$(dirname "$0")/.."
rm -f output/KILL
rm -rf output/drafts output/trace.jsonl output/status.json output/live.log output/digest.md output/triage.json output/calendar.json
export IG_STEP_DELAY=0.5
python3 run.py &
AGENT_PID=$!
sleep 2
echo "--- arming kill switch: touch output/KILL ---"
touch output/KILL
set +e
wait "$AGENT_PID"
CODE=$?
set -e
echo "--- agent exit code: $CODE (130 = stopped cleanly by kill switch) ---"
echo "--- final status ---"
cat output/status.json
echo "--- last trace lines ---"
tail -n 5 output/trace.jsonl
rm -f output/KILL
echo "--- kill switch disarmed (rm output/KILL) ---"
echo "--- to see a full run instead: python3 run.py ---"
