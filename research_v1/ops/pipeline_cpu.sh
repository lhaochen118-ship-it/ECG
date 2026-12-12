#!/bin/bash
# research_v1 CPU pipeline (local 4 vCPU): G0-B null -> power -> analyse; G0-C CPU-model panel on screen tasks.
# Each step writes a marker in $LOGS so the agent wakes only on completions.
set -u
cd /home/user/ECG
. /home/user/venv-rv1/bin/activate
LOGS=/tmp/claude-0/s/639747784060/scratchpad/logs
while pgrep -f "sim.py null" >/dev/null; do sleep 60; done
echo "$(date -u +%H:%M) G0-B null finished" >> $LOGS/pipeline.log
python research_v1/jobs/G0-B/sim.py null --workers 3 >> $LOGS/g0b_null.log 2>&1   # resume: completes any gap
python research_v1/jobs/G0-B/sim.py power --workers 3 > $LOGS/g0b_power.log 2>&1
python research_v1/jobs/G0-B/analyse.py > $LOGS/g0b_analyse.log 2>&1
echo "$(date -u +%H:%M) G0-B power+analyse done: $(tail -1 $LOGS/g0b_analyse.log)" >> $LOGS/pipeline.log
while pgrep -f "run_g0c.py" >/dev/null; do sleep 60; done
SCREEN=$(python -c "import csv; print(','.join(r['slug'] for r in csv.DictReader(open('research_v1/jobs/G0-D/dataset_manifest.csv')) if r['partition']=='screen'))")
RV1_THREADS=2 python research_v1/jobs/G0-C/run_g0c.py --tasks "$SCREEN" \
  --models lightgbm,xgboost,catboost,realmlp,memory,egc,egc_refit --workers 2 \
  --out research_v1/jobs/G0-C/raw/panel_cpu > $LOGS/g0c_panel_cpu.log 2>&1
echo "$(date -u +%H:%M) G0-C CPU panel done" >> $LOGS/pipeline.log
