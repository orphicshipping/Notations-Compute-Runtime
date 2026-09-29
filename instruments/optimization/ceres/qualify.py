"""Exercise the actual generated Python binding against the Ceres provider."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path


def sha(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def module(path):
    spec = importlib.util.spec_from_file_location("scr_ceres_generated", path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--binding", type=Path, required=True)
    parser.add_argument("--model-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    api = module(args.binding)
    library = api.Library(args.library, expected_sha256=sha(args.library))
    truth = [2.5, -0.4, 0.7]
    x = [i / 10.0 for i in range(48)]
    y = [truth[0] * math.exp(truth[1] * value) + truth[2] for value in x]
    parameters, residuals, diagnostics = library.fit_exponential(x, y, [1.0, -0.1, 0.0])
    parameter_error = max(abs(a-b) for a, b in zip(parameters, truth))
    residual_error = max(abs(value) for value in residuals)
    if parameter_error > 1e-6 or residual_error > 1e-7:
        raise AssertionError((parameters, parameter_error, residual_error))
    if not (diagnostics[1] < diagnostics[0] and diagnostics[2] >= 1):
        raise AssertionError("Ceres diagnostics did not show a successful improvement")

    report = {
        "schema": "scr.ceres-qualification.v1",
        "status": "passed",
        "library_sha256": sha(args.library),
        "contract_sha256": api.CONTRACT_SHA256,
        "model_report_sha256": sha(args.model_report),
        "samples": len(x),
        "truth": truth,
        "parameters": parameters,
        "parameter_max_abs_error": parameter_error,
        "residual_max_abs_error": residual_error,
        "initial_cost": diagnostics[0],
        "final_cost": diagnostics[1],
        "successful_steps": diagnostics[2],
        "scope": "synthetic exact exponential calibration; no physical calibration or global solver guarantee",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
