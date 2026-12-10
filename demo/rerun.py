#!/usr/bin/env python3
"""Build both original PR revisions and run the historical downstream suite in fresh containers."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "inputs"
REVISIONS = {
    "base": "044020f44b36930b863b930f3ee8fa1e9f750469",
    "head": "9857ee40aff02516fd89a1be11169bfb8c38e136",
    "before": "ae5825932bd0ec73dd98d389bf7b4b7cf9197cc7",
    "fixed": "3feac61a67221f7659374c2ea0dd618cb253a5c1",
}
PLATFORM = "linux/amd64"
DOCKER = ["docker", "run", "--rm", "--platform", PLATFORM, "--network", "none",
          "--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit=512"]
LOGGING = "source/lib/concurrent-ruby/concurrent/concern/logging.rb"
NAME_ERROR = "uninitialized constant ActiveSupport::LoggerThreadSafeLevel::Logger"
SETUP = "cp /opt/concurrent_ruby.jar lib/concurrent-ruby/concurrent/concurrent_ruby.jar"

def check(ok, message):
    if not ok:
        raise SystemExit(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def marker(log, name):
    lines = [line for line in log.splitlines() if line.startswith(name + " ")]
    check(len(lines) == 1, "Missing or duplicate " + name)
    return json.loads(lines[0].split(" ", 1)[1])

def prepare(work):
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, path = line.split("  ", 1)
        check(sha((ROOT / path).read_bytes()) == digest, "Checksum mismatch: " + path)
    logging = {}
    for label, revision in REVISIONS.items():
        archive = INPUT / (label + ".tar.gz")
        with tarfile.open(archive) as source:
            check(source.pax_headers.get("comment") == revision, "Wrong git archive: " + label)
            if label in ("base", "head"):
                logging[label] = sha(source.extractfile(LOGGING).read())
        dest = work / (label + ".tar")
        with gzip.open(archive, "rb") as source, dest.open("wb") as output:
            shutil.copyfileobj(source, output)
        if label in ("before", "fixed"):
            # Leave specs, library files and the Rails 7.0 appraisal untouched.
            with tarfile.open(dest, "a") as out:
                for name in ("Gemfile", "Gemfile.lock"):
                    content = (INPUT / name).read_bytes()
                    entry = tarfile.TarInfo("source/" + name)
                    entry.size = len(content)
                    out.addfile(entry, io.BytesIO(content))
        dest.chmod(0o444)
    shutil.copyfile(INPUT / "provenance.rb", work / "provenance.rb")
    (work / "provenance.rb").chmod(0o444)
    return logging

def run_log(args, file):
    with file.open("w") as out:
        result = subprocess.run(args, stdout=out, stderr=subprocess.STDOUT)
    return result.returncode, file.read_text()

def main():
    out = Path(tempfile.mkdtemp(prefix="replay-results-", dir=ROOT))
    print("Evidence directory:", out, flush=True)
    with tempfile.TemporaryDirectory(prefix="commitkin-jp-") as tmp:
        work = Path(tmp).resolve()
        logging = prepare(work)
        imagefile = work / "image.id"
        subprocess.run(["docker", "build", "--platform", PLATFORM, "--network", "none",
                        "--iidfile", str(imagefile), str(INPUT)], check=True)
        image = imagefile.read_text().strip()
        results = {}
        artifacts = {}
        for side in ("base", "head"):
            dest = work / side
            dest.mkdir()
            cmd = DOCKER + ["-v", f"{work}/{side}.tar:/inputs/source.tar:ro", "--tmpfs", "/output",
                    "-e", "COMMITKIN_BUILD_SETUP=" + SETUP, image, "sh", "-ec",
                    "ruby /suite.rb build concurrent-ruby.gemspec concurrent-ruby >&2 && cat /output/change.gem"]
            artifact = dest / "change.gem"
            build_log = out / (side + "-build.log")
            with artifact.open("wb") as binary, build_log.open("w") as log:
                result = subprocess.run(cmd, stdout=binary, stderr=log)
            check(result.returncode == 0, build_log.read_text())
            artifact.chmod(0o444)
            artifacts[side] = sha(artifact.read_bytes())
        check(artifacts["base"] != artifacts["head"], "Expected distinct artifacts")
        for name, side, consumer in [("base", "base", "before"), ("candidate-1", "head", "before"),
                                      ("candidate-2", "head", "before"), ("control", "head", "fixed")]:
            cmd = DOCKER + ["-v", f"{work}/{consumer}.tar:/inputs/source.tar:ro",
                "-v", f"{work}/{side}/change.gem:/inputs/change.gem:ro",
                "-v", f"{work}/provenance.rb:/provenance.rb:ro", "-e", "CI=true", "-e", "RAILS_ENV=test",
                "-e", "LOGGING_SHA=" + logging[side], "-e", "COMMITKIN_SETUP=bundle exec ruby /provenance.rb",
                "-e", 'COMMITKIN_COMMAND=["bundle","exec","rspec"]', image, "ruby", "/suite.rb",
                "test", "Gemfile.lock", "concurrent-ruby"]
            code, log = run_log(cmd, out / (name + ".log"))
            check("COMMITKIN_TEST_START\n" in log, "Setup failed:\n" + log)
            package = marker(log, "COMMITKIN_BUNDLE")
            source = marker(log, "REPLAY_SOURCE")
            check(package["installed"] == package["artifact"] == artifacts[side], "Wrong installed archive")
            check(source["sha256"] == logging[side], "Wrong producer source")
            test = log.split("COMMITKIN_TEST_START\n", 1)[1]
            summary = re.search(r"^(\d+ examples?, \d+ failures?[^\n]*)$", test, re.M)
            check(summary, "Missing RSpec summary:\n" + test)
            errors = re.findall(r"An error occurred while loading (\./spec/[\w/]+\.rb)\.", test)
            if name.startswith("candidate"):
                check(code == 1 and len(set(errors)) == len(errors) == 7 and test.count(NAME_ERROR) == len(errors)
                      and test.count("Failure/Error: require 'active_record'") == len(errors)
                      and test.count("NameError:") == len(errors)
                      and summary[1] == "0 examples, 0 failures, 7 errors occurred outside of examples", "Unexpected load error:\n" + test)
            else:
                check(code == 0 and summary[1] == "74 examples, 0 failures",
                      "Expected passing suite:\n" + test)
            results[name] = dict(producer=REVISIONS[side], downstream=REVISIONS[consumer],
                                 exit=code, summary=summary[1], load_errors=errors,
                                 error=NAME_ERROR if errors else None, **package, logging_sha256=source["sha256"])
            print(f"{name:12s} exit {code}   {summary[1]}", flush=True)
        check(len({r["dependencies"] for r in results.values()}) == 1, "Dependency drift")
        check(results["candidate-1"] == results["candidate-2"], "Candidate failures differed")
        check(results["base"]["summary"] == results["control"]["summary"], "Control ran different example count")
        report = dict(platform=PLATFORM, image=image, command=["bundle", "exec", "rspec"], attempts=results)
        (out / "results.json").write_text(json.dumps(report, indent=2) + "\n")
        print(NAME_ERROR)
        print("Verified the expected four outcomes and a common dependency fingerprint.")

if __name__ == "__main__":
    main()
