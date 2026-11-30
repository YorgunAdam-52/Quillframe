"""Verify the packaged Windows backend without opening an interactive GUI."""
from pathlib import Path
import json
import os
import queue
import subprocess
import tempfile
import threading
import urllib.request

root = Path(__file__).resolve().parents[1]
portable = root / "READY_TO_SHARE" / "Quillframe"
app = portable / "resources" / "app"
python = portable / "runtime" / "python" / "python.exe"
for file in (
    portable / "Quillframe.exe", python, app / "main.js",
    app / "app" / "index.html", app / "app" / "vendor" / "pdf.min.mjs",
    app / "app" / "vendor" / "pdf.worker.min.mjs",
    app / "backend" / "server.py", app / "THIRD_PARTY_NOTICES.txt",
):
    assert file.is_file(), f"Missing {file}"
assert not (portable / "resources" / "app.asar").exists()
assert (portable / "data").is_dir()
assert not any((portable / "data").iterdir()), "Portable data must be empty"
with tempfile.TemporaryDirectory() as directory:
    token = "ci-smoke-token"
    proc = subprocess.Popen(
        [str(python), "-u", str(app / "backend" / "server.py"), "--data", directory],
        cwd=app, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env={**os.environ, "QF_TOKEN": token, "PYTHONUTF8": "1"}, text=True,
        encoding="utf-8",
    )
    lines = queue.Queue()
    threading.Thread(target=lambda: lines.put(proc.stdout.readline()), daemon=True).start()
    try:
        line = lines.get(timeout=20)
        assert line, "Packaged backend did not start"
        origin = "http://127.0.0.1:" + str(json.loads(line)["port"])
        def fetch(route):
            request = urllib.request.Request(origin + route, headers={"X-Quillframe-Token": token})
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.read()
        assert b"Quillframe" in fetch("/")
        assert "state" in json.loads(fetch("/api/state"))
        assert json.loads(fetch("/api/bestiary/index"))["sources"] == {}
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
        if proc.returncode:
            raise RuntimeError(proc.stderr.read())
assert not any((portable / "data").iterdir())
print("PASS packaged runtime, static UI, local SQLite backend, empty distribution data and shutdown")
