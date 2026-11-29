import subprocess
import sys
from threading import Lock
from pathlib import Path

from flask import Flask, jsonify, send_from_directory


ROOT_DIR = Path(__file__).resolve().parent
WEB_DIR = ROOT_DIR / "app"

app = Flask(__name__)
refresh_lock = Lock()


@app.post("/api/yenile")
def yenile():
    scripts = (ROOT_DIR / "core" / "basic.py", ROOT_DIR / "core" / "testler.py")
    errors = []

    with refresh_lock:
        for script in scripts:
            try:
                subprocess.run(
                    [sys.executable, str(script)],
                    cwd=ROOT_DIR,
                    capture_output=True,
                    text=True,
                    check=True,
                )
            except subprocess.CalledProcessError as error:
                details = error.stderr.strip() or error.stdout.strip() or str(error)
                errors.append({"script": script.name, "error": details})

    if errors:
        return jsonify({"error": "Bazı veriler yenilenemedi.", "details": errors}), 500
    return jsonify({"message": "Veriler güncellendi."})


@app.get("/")
def home():
    return send_from_directory(WEB_DIR, "index.html")


@app.get("/testler.html")
def testler():
    return send_from_directory(WEB_DIR, "testler.html")


@app.get("/veriler.json")
def veriler():
    return send_from_directory(ROOT_DIR, "veriler.json")


@app.get("/vtesteriler.json")
def test_verileri():
    return send_from_directory(ROOT_DIR, "vtesteriler.json")


@app.get("/favicon.ico")
def favicon():
    return send_from_directory(ROOT_DIR, "favicon.ico")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8082)
