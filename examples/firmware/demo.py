"""Generate a sample bundle from a manually labelled fixture. No AI call."""

import json
import subprocess
import sys
from pathlib import Path

tool = Path(__file__).resolve().parents[2] / "tools" / "romrefine.py"
plan = json.loads(subprocess.check_output([sys.executable, tool, "plan"]))
finding = {
    "id": "SENSOR-01",
    "file": "src/sensor.c",
    "line": 5,
    "severity": "High",
    "evidence": "while ((*status & 1u) == 0u) {",
    "impact": "If READY stays clear, the caller cannot service the next main-loop task.",
    "fix": "Bound the wait with a monotonic deadline and propagate a timeout to the caller.",
}
print(json.dumps({"plan": plan, "findings": [finding]}, indent=2))
