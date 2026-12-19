"""Reproduce Windows release checks on a disposable server. Only synthetic files are used."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree

from scripts import start_local
from scripts.check_downloads import check, SAMPLES

ROOT = start_local.ROOT
REPORT = Path("tmp/verification/pytest.xml")


def suite() -> None:
    start_local.check_environment(install=False)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-ra", f"--junitxml={REPORT}"],
                   check=True)
    cases = list(ElementTree.parse(REPORT).iter("testcase"))
    if not cases or any(c.find("skipped") is not None for c in cases):
        raise SystemExit("No results or skipped tests. Inspect the pytest report.")
    print(f"Passed {len(cases)} tests with no skips.")


def reference_browser() -> None:
    port = start_local.free_port()
    process = start_local.serve(port)
    try:
        start_local.verify_listener(process, port)
        env = dict(os.environ, SDQC_QA_PORT=str(port))
        subprocess.run(["node", "scripts/release_browser.cjs", "reference"], env=env, check=True)
    finally:
        start_local.stop(process)
    rows = check("reference", SAMPLES / "srs_reference_example.csv", {
        2: ["MISSING", "Signal: MISSING - Matches a configured missing marker."],
        3: ["INVALID", "Signal: INVALID - Expected a numeric measurement. Check the text or notation."],
        4: ["NEEDS_REVIEW", "Signal: NEEDS_REVIEW - Above the inclusive upper bound."],
    })
    means = [r[3] for r in rows if len(r) > 3 and r[0] == "Signal" and r[1].startswith("Group ")]
    if means != ["222.05", "24.1"]:
        raise SystemExit("Unexpected statistics for Signal.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true", help="Also run the Chrome example check.")
    args = parser.parse_args()
    os.chdir(ROOT)
    suite()
    if args.browser:
        reference_browser()


if __name__ == "__main__":
    main()
