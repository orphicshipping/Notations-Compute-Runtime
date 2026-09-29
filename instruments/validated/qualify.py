"""Qualify the pinned JuliaIntervals subprocess instrument."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess


def sha(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(julia, project, runner, operation, values):
    command = [str(julia), "--startup-file=no", f"--project={project}", str(runner),
               operation, *[format(float(value), ".17g") for value in values]]
    completed = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, timeout=60, check=False)
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr[-4000:])
    return completed.stdout.splitlines(), command


def parse_enclosure(lines):
    if len(lines) != 1:
        raise ValueError("unexpected enclosure output")
    fields = lines[0].split()
    if len(fields) != 3 or fields[0] != "enclosure":
        raise ValueError("malformed enclosure output")
    lo, hi = map(float, fields[1:])
    if not (math.isfinite(lo) and math.isfinite(hi) and lo <= hi):
        raise ValueError("invalid enclosure")
    return [lo, hi]


def parse_roots(lines):
    if not lines:
        raise ValueError("missing root output")
    head = lines[0].split()
    if len(head) != 2 or head[0] != "count":
        raise ValueError("malformed root count")
    count = int(head[1])
    if count < 0 or count > 32 or len(lines) != count + 1:
        raise ValueError("root count mismatch")
    rows = []
    for line in lines[1:]:
        fields = line.split()
        if len(fields) != 5 or fields[0] != "root":
            raise ValueError("malformed root record")
        status, convergence = fields[1:3]
        if status not in {"unique", "unknown"}:
            raise ValueError("unsupported root status")
        lo, hi = map(float, fields[3:])
        if not (math.isfinite(lo) and math.isfinite(hi) and lo <= hi):
            raise ValueError("invalid root enclosure")
        rows.append({"status": status, "convergence": convergence, "lo": lo, "hi": hi})
    return rows


def contains(interval, value):
    return interval[0] <= value <= interval[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--julia", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    commands = []
    enclosure_lines, command = run(args.julia, args.project, args.runner,
                                   "enclose_quadratic", [1, 0, 1, 1, 2])
    commands.append(command)
    enclosure = parse_enclosure(enclosure_lines)
    if not (contains(enclosure, 2.0) and contains(enclosure, 5.0)):
        raise AssertionError("interval evaluation does not enclose endpoint extrema")

    roots1_lines, command = run(args.julia, args.project, args.runner,
                               "roots_quadratic", [1, 0, -2, 0, 2])
    commands.append(command)
    roots1 = parse_roots(roots1_lines)
    if len(roots1) != 1 or roots1[0]["status"] != "unique" or not (
            roots1[0]["lo"] <= math.sqrt(2) <= roots1[0]["hi"]):
        raise AssertionError("sqrt(2) was not uniquely enclosed")

    roots2_lines, command = run(args.julia, args.project, args.runner,
                               "roots_quadratic", [1, 0, -1, -2, 2])
    commands.append(command)
    roots2 = parse_roots(roots2_lines)
    if len(roots2) != 2 or any(row["status"] != "unique" for row in roots2):
        raise AssertionError("two-root classification was not unique")
    for expected in (-1.0, 1.0):
        if not any(row["lo"] <= expected <= row["hi"] for row in roots2):
            raise AssertionError("expected root is not enclosed")

    none_lines, command = run(args.julia, args.project, args.runner,
                              "roots_quadratic", [1, 0, 1, -2, 2])
    commands.append(command)
    if parse_roots(none_lines):
        raise AssertionError("root-free interval produced a candidate root")

    report = {
        "schema": "scr.validated-numerics-qualification.v1",
        "status": "passed",
        "julia_executable_sha256": sha(args.julia),
        "project_sha256": sha(args.project / "Project.toml"),
        "runner_sha256": sha(args.runner),
        "interval_arithmetic_version": "1.0.12",
        "interval_root_finding_version": "0.7.2",
        "enclosure": enclosure,
        "sqrt2_root": roots1,
        "two_roots": roots2,
        "root_free_count": 0,
        "commands": [[Path(row[0]).name, *row[1:]] for row in commands],
        "scope": "binary64 input endpoints; quadratic interval evaluation and all-root isolation only; no physical uncertainty or proof of arbitrary models",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
