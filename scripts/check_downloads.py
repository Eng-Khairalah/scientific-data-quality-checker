"""Compare synthetic Chrome downloads with independent expectations (no app imports)."""

import csv
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path

OUT = Path("tmp/m7-qa")
SAMPLES = Path("data/samples")


class Report(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.cell = None

    def handle_starttag(self, tag, attrs):
        assert tag not in {"script", "object", "embed", "iframe", "link", "form", "base"}
        for key, value in attrs:
            assert not key.startswith("on") and key not in {"href", "src", "srcdoc", "action"}
        if tag == "tr":
            self.rows.append([])
        if tag in {"td", "th"}:
            self.cell = ""

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data

    def handle_endtag(self, tag):
        if tag in {"td", "th"}:
            self.rows[-1].append(self.cell.strip())
            self.cell = None


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f, strict=True))


def check(name, path, exceptions):
    before = read(path)
    after = read(OUT / (name + ".csv"))
    assert [row[:-2] for row in after] == before
    assert after[0][-2:] == ["quality_status", "quality_reasons"]
    for i, row in enumerate(after[1:], 1):
        assert row[-2:] == exceptions.get(i, ["VALID", ""]), (name, i)
    source = (OUT / (name + ".html")).read_text(encoding="utf-8")
    assert sha256(path.read_bytes()).hexdigest() in source
    report = Report()
    report.feed(source)
    report.close()
    print(name, len(after) - 1, "rows preserved")
    return report.rows


if __name__ == "__main__":
    env = check("environment", SAMPLES / "environmental_observations.csv", {
        4: ["MISSING", "AirTemp_C: MISSING - Blank cell."],
        6: ["INVALID", "AirTemp_C: INVALID - Expected a numeric measurement. Check the text or notation."],
        10: ["NEEDS_REVIEW", "AirTemp_C: NEEDS_REVIEW - Above the inclusive upper bound."],
    })
    physics = check("physics", SAMPLES / "physics_measurements.csv", {})
    check("edge", OUT / "edge-original.csv", {
        3: ["MISSING", "reading: MISSING - Blank cell."],
        9: ["NEEDS_REVIEW", "reading: NEEDS_REVIEW - Above the inclusive upper bound."],
    })

    def groups(rows, name):
        return [r[2:6] for r in rows if r[0] == name and r[1].startswith("Group ")]

    assert groups(env, "AirTemp_C") == [
        ["8", "15.375", "10.0", "32.0"], ["7", "13.0", "10.0", "16.0"]]
    assert groups(physics, "Extension_mm") == [["8", "7.0", "0.0", "14.0"]] * 2
    assert groups(physics, "Force_N") == [["8", "1.75", "0.0", "3.5"]] * 2
    bounds, = [r[8:10] for r in env if r[:2] == ["AirTemp_C", "Automatic IQR"]]
    assert bounds == ["6.5", "20.5"]
    assert [(r[0], r[5]) for r in env if len(r) > 6 and r[6] == "Median"] == [
        ("4", "13.0"), ("6", "13.0")]
    print("Verified real file hashes, all fields, annotations, groups, bounds and median estimates")
