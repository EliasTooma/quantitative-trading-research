"""Run public checks without overwriting tracked figures or requiring licensed data."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def main():
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONUTF8="1")
    env.pop("PYTHONOPTIMIZE", None)
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                   check=True, cwd=ROOT, env=env)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        charts = work / "Charts"
        charts.mkdir()
        research = work / "research"
        shutil.copytree(ROOT / "research", research)
        for study in range(12, 21):
            args = [sys.executable, str(research / f"{study}-analysis.py")]
            if study == 15:
                args.extend(["--output", str(charts)])
            before = set(charts.iterdir())
            result = subprocess.run(args, cwd=work, env=env, capture_output=True, text=True, encoding="utf8")
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
            new = set(charts.iterdir()) - before
            if len(new) != (4 if study == 15 else 1) or any(p.stat().st_size == 0 for p in new):
                raise RuntimeError(f"Unexpected chart output for Study {study}")
            print(f"Study {study} passed, rebuilt {len(new)} figure(s)", flush=True)


if __name__ == "__main__":
    main()
