"""Pre-registered analysis for E2-CONTROLS (written before the full run). Usage: python analysis.py [smoke|screening|full]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from research_v5.common.analysis import analyse  # noqa: E402

if __name__ == "__main__":
    level = sys.argv[1] if len(sys.argv) > 1 else "full"
    s, v = analyse("E2-CONTROLS", level)
    print(json.dumps(v, indent=1))
