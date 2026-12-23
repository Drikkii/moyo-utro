import pathlib, subprocess, sys
log = subprocess.run([sys.executable, "scripts/fetch_delivery.py"], capture_output=True, text=True)
data = pathlib.Path("work/delivery.txt")
lines = data.read_text(encoding="utf-8").splitlines() if data.exists() else []
pathlib.Path("results/probe.txt").write_text("\n".join([log.stdout, log.stderr] + lines[:4] + lines[40:44] + lines[-6:]), encoding="utf-8")
