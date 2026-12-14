import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
server = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "earth.api:app", "--reload", "--port", "8010"],
    cwd=root / "services",
)
try:
    subprocess.run(
        [shutil.which("npm"), "run", "dev"], cwd=root / "apps/web", check=True
    )
finally:
    server.terminate()
    server.wait()
