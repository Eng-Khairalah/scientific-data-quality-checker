"""Synthetic M7 timing protocol. Run from the root with python -m scripts.benchmark."""

import argparse
import ctypes
import gc
from hashlib import sha256
from io import BytesIO
import json
from random import Random
import re
from statistics import mean, median
import subprocess
import sys
from time import perf_counter_ns

from sdqc.analyzer import analyze
from sdqc.config import build_config
from sdqc.loader import load_csv
from sdqc.models import MAX_BYTES
from sdqc.profiler import profile_dataset
from sdqc.recommendations import generate_recommendations
from sdqc.reporting import generate_annotated_csv, generate_html_report

SEED = 731029
CASES = {"small": (1000, 10), "reference": (10000, 20), "large": (50000, 20),
         "limit": (100000, 20), "wide": (1000, 100)}
FIELDS = ("parse", "profile", "configure", "analyze", "recommend", "csv", "html")


def generate(rows: int, columns: int, mixed: bool) -> tuple[bytes, list[int]]:
    """Version 1. Consume one draw for every cell, including injected faults."""
    rng = Random(SEED)
    buf = BytesIO()
    buf.write((",".join(f"Sensor_{i + 1}" for i in range(columns)) + "\n").encode())
    counts = [0, 0, 0]
    for row in range(rows):
        values = []
        for column in range(columns):
            n = rng.randrange(10001)
            position = (row * columns + column) % 997
            if mixed and position < 3:
                counts[position] += 1
                values.append(("", "bad", "9999.00")[position])
            else:
                values.append(f"{n // 100}.{n % 100:02d}")
        buf.write((",".join(values) + "\n").encode())
    if buf.tell() > MAX_BYTES:
        raise ValueError("Synthetic input exceeds the byte limit.")
    return buf.getvalue(), counts


def peak_mib() -> float | None:
    """Process high-water mark, including interpreter and untimed work."""
    if sys.platform == "win32":
        class Counters(ctypes.Structure):
            _fields_ = [("size", ctypes.c_uint32), ("faults", ctypes.c_uint32),
                        ("peak", ctypes.c_size_t), ("rest", ctypes.c_size_t * 7)]

        api = ctypes.WinDLL("kernel32")
        api.GetCurrentProcess.restype = ctypes.c_void_p
        info = Counters()
        info.size = ctypes.sizeof(info)
        if not api.K32GetProcessMemoryInfo(ctypes.c_void_p(api.GetCurrentProcess()),
                                            ctypes.byref(info), info.size):
            raise OSError("Cannot read process memory counters.")
        return round(info.peak / (1024 ** 2), 2)
    if sys.platform in ("linux", "darwin"):
        import resource
        divisor = 1024 if sys.platform == "linux" else 1024 ** 2
        return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / divisor, 2)
    return None


def once(raw, expected, shape):
    """No generation, network, cache, rendering, serialization or oracle inside the target."""
    gc.collect()
    start = perf_counter_ns()
    data = load_csv("sensors.csv", raw)
    parsed = perf_counter_ns()
    profiles = profile_dataset(data)
    profiled = perf_counter_ns()
    config = build_config(data, profiles, measurements=data.headers)
    configured = perf_counter_ns()
    result = analyze(data, config, profiles=profiles)
    analyzed = perf_counter_ns()
    notes = generate_recommendations(result)
    finished = perf_counter_ns()
    csv = generate_annotated_csv(result)
    exported = perf_counter_ns()
    html = generate_html_report(result, recommendations=notes)
    rendered = perf_counter_ns()

    m = result.metrics
    counts = [m.missing_cells, m.invalid_cells, m.suspicious_cells]
    if (data.shape != shape or counts != expected or notes.summary.total != sum(expected)
            or m.coverage.evaluated != shape[0] * shape[1] - sum(expected[:2])
            or csv.record_count != shape[0] or html.total_issues != sum(expected)):
        raise ValueError("The completed scientific result differs from the generated workload.")
    stable = re.sub(rb'((?:Analysis completed|Report timestamp)</span><span class="meta-value">)[^<]+',
                    rb'\1', html.content)
    digest = sha256(csv.content)
    digest.update(stable)
    for column in result.columns:
        digest.update(repr(column.statistics).encode())
    for note in notes.notes:
        digest.update(repr((note.identity, note.method, note.rationale)).encode())
    checks = (m.affected_rows, csv.size_bytes, html.size_bytes, digest.hexdigest())
    times = (start, parsed, profiled, configured, analyzed, finished, exported, rendered)
    elapsed = {k: (b - a) / 1e9 for k, a, b in zip(FIELDS, times, times[1:])}
    elapsed["total"] = (finished - start) / 1e9
    return checks, elapsed


def run(case: str, mixed: bool):
    shape = CASES[case]
    raw, expected = generate(*shape, mixed)
    official = case == "reference"
    baseline = once(raw, expected, shape)[0] if official else None
    runs = []
    for _ in range(5 if official else 1):
        checks, times = once(raw, expected, shape)
        if baseline is not None and checks != baseline:
            raise ValueError("Repeated output differs from the warm-up.")
        runs.append(times)
    totals = [r["total"] for r in runs]
    return dict(case=case, mixed=mixed, shape=shape, seed=SEED, bytes=len(raw),
                sha256=sha256(raw).hexdigest(), issues=expected, affected=checks[0],
                csv_bytes=checks[1], html_bytes=checks[2], result_digest=checks[3],
                runs=runs, minimum=min(totals), median=median(totals), maximum=max(totals),
                mean=mean(totals), rows_per_second=round(shape[0] / median(totals), 2),
                peak_mib=peak_mib(), passed=max(totals) <= 5 if official else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--quality", choices=("clean", "mixed"))
    args = parser.parse_args()
    if args.case and args.quality:
        print(json.dumps(run(args.case, args.quality == "mixed")))
        return
    for case in [args.case] if args.case else CASES:
        for quality in [args.quality] if args.quality else ("clean", "mixed"):
            subprocess.run([sys.executable, "-m", "scripts.benchmark", "--case", case,
                            "--quality", quality], check=True)


if __name__ == "__main__":
    main()
