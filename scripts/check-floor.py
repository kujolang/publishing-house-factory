"""Run the Playwright checks against a short-lived local server."""

from pathlib import Path
import socket
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    port = str(s.getsockname()[1])
server = subprocess.Popen(
    [sys.executable, "src/factory.py", "serve", "--port", port],
    cwd=root,
    stdout=subprocess.PIPE,
    text=True,
)
try:
    if not server.stdout.readline().startswith("Factory Floor:"):
        raise SystemExit("Local viewer unavailable")
    subprocess.run(
        ["node", "scripts/check-desk.mjs", port, *sys.argv[1:]],
        cwd=root,
        timeout=120,
        check=True,
    )
finally:
    server.terminate()
    server.wait(timeout=8)
