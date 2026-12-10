#!/usr/bin/env python3
"""Run the native Commitkin comparison against the bundled historical snapshots."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import rerun

parser = argparse.ArgumentParser()
parser.add_argument("commitkin", type=Path, help="Commitkin source checkout with the RSpec runner fix")
args = parser.parse_args()
runner = args.commitkin.resolve() / "runner"
with tempfile.TemporaryDirectory(prefix="commitkin-jp-native-") as tmp:
    work = Path(tmp).resolve()
    rerun.prepare(work)
    overlay = {"Replace": {str(runner / "historical_jp_test.go"): str(rerun.ROOT / "observed" / "native-fixed.go.txt")}}
    (work / "overlay.json").write_text(json.dumps(overlay))
    imagefile = work / "image.id"
    subprocess.run(["docker", "build", "--platform", rerun.PLATFORM, "--network", "none",
                    "--iidfile", str(imagefile), "-f", str(rerun.ROOT / "Dockerfile.native"),
                    str(rerun.INPUT)], check=True)
    env = dict(os.environ, DEMO_SOURCES=str(work), DEMO_IMAGE=imagefile.read_text().strip(),
               DOCKER_DEFAULT_PLATFORM=rerun.PLATFORM)
    subprocess.run(["go", "-C", str(runner), "test", "-v", "-count=1", "-overlay", str(work / "overlay.json"),
                    "-run", "^TestHistoricalJPPrefecture$", "-timeout", "20m"], env=env, check=True)
