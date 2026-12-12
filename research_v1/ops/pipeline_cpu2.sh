#!/bin/bash
# continuation of pipeline_cpu.sh after the EGC cost fix: wait G0-B power -> analyse -> G0-C CPU panel (screen tasks)
set -u
cd /home/user/ECG
. /home/user/venv-rv1/bin/activate
LOGS=/tmp/claude-0/s/639747784060/scratchpad/logs
while pgrep -f "sim.py power" >/dev/null; do sleep 60; done
python research_v1/jobs/G0-B/sim.py power --workers 3 >> $LOGS/g0b_power.log 2>&1   # resume: completes any gap
python research_v1/jobs/G0-B/analyse.py > $LOGS/g0b_analyse.log 2>&1
echo "$(date -u +%H:%M) G0-B power+analyse done: $(tail -1 $LOGS/g0b_analyse.log)" >> $LOGS/pipeline.log
SCREEN=$(python -c "import csv; print(','.join(r['slug'] for r in csv.DictReader(open('research_v1/jobs/G0-D/dataset_manifest.csv')) if r['partition']=='screen'))")
RV1_THREADS=2 python research_v1/jobs/G0-C/run_g0c.py --tasks "$SCREEN" \
  --models lightgbm,xgboost,catboost,realmlp,memory,egc --workers 2 \
  --out research_v1/jobs/G0-C/raw/panel_cpu > $LOGS/g0c_panel_cpu.log 2>&1
echo "$(date -u +%H:%M) G0-C CPU panel done" >> $LOGS/pipeline.log
