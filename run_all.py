"""
run_all.py — Start all FertiQ agents simultaneously.

Ports:
  5000 — Crop Recommendation Agent  (App.py)
  5001 — Market Price Agent
  5002 — Weather Agent
  5003 — Yield Prediction Agent
"""

import subprocess
import sys
import os
import time

BASE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

agents = [
    ("Crop Recommendation", BASE,                                              "App.py",         5000),
    ("Market Price",        os.path.join(BASE, "Agents", "Market_agent"),      "app.py",         5001),
    ("Weather",             os.path.join(BASE, "Agents", "Weather_agent"),     "app.py",         5002),
    ("Yield Prediction",    os.path.join(BASE, "Agents", "Yield_prediction_agent"), "app.py",    5003),
]

procs = []
for name, cwd, script, port in agents:
    p = subprocess.Popen(
        [PY, script],
        cwd=cwd,
    )
    procs.append(p)
    print(f"✅ {name} Agent started → http://localhost:{port}")
    time.sleep(0.5)

print("\nAll agents running. Press Ctrl+C to stop all.\n")

try:
    for p in procs:
        p.wait()
except KeyboardInterrupt:
    print("\nStopping all agents...")
    for p in procs:
        p.terminate()
