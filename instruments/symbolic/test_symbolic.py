from copy import deepcopy
import math
from pathlib import Path

import pytest

from instruments.symbolic import sympy_model

ROOT = Path(__file__).resolve().parent
MODEL = sympy_model.load(ROOT / "exponential_calibration.json")


def test_expected_residual_and_symbolic_jacobian():
    report, _, expr, jac, symbols = sympy_model.compile_model(MODEL)
    values = {symbols["a"]: 2.5, symbols["b"]: -0.4, symbols["c"]: 0.7,
              symbols["x"]: 1.25, symbols["y"]: 2.5 * math.exp(-0.5) + 0.7}
    assert abs(float(expr.evalf(subs=values))) < 1e-12
    expected = [math.exp(-0.5), 2.5 * 1.25 * math.exp(-0.5), 1.0]
    assert [float(item.evalf(subs=values)) for item in jac] == pytest.approx(expected, rel=1e-12, abs=1e-12)
    assert report["variables"] == ["a", "b", "c"]


def test_symbolic_jacobian_matches_central_difference():
    _, _, expr, jac, symbols = sympy_model.compile_model(MODEL)
    point = {"a": 1.7, "b": -0.25, "c": 0.2, "x": 0.9, "y": 1.1}
    h = 1e-6
    for variable, derivative in zip(MODEL["variables"], jac):
        plus = dict(point)
        minus = dict(point)
        plus[variable] += h
        minus[variable] -= h

        def evaluate(mapping):
            return float(expr.evalf(subs={symbols[k]: v for k, v in mapping.items()}))

        numeric = (evaluate(plus) - evaluate(minus)) / (2*h)
        analytic = float(derivative.evalf(subs={symbols[k]: v for k, v in point.items()}))
        assert analytic == pytest.approx(numeric, rel=1e-7, abs=1e-8)


def test_compilation_is_reproducible():
    a = sympy_model.compile_model(MODEL)[:2]
    b = sympy_model.compile_model(deepcopy(MODEL))[:2]
    assert a == b
    assert "std::exp" in a[1]
    assert "SCR_SYMBOLIC_MODEL_SHA256" in a[1]


@pytest.mark.parametrize("fault", [
    "unknown_field", "unsafe_name", "duplicate", "unknown_symbol", "bad_op",
    "bad_power", "too_many_symbols", "boolean_literal",
])
def test_refuses_unbounded_or_ambiguous_models(fault):
    value = deepcopy(MODEL)
    if fault == "unknown_field":
        value["python"] = "import os"
    elif fault == "unsafe_name":
        value["variables"][0] = "../a"
    elif fault == "duplicate":
        value["variables"][1] = value["variables"][0]
    elif fault == "unknown_symbol":
        value["expression"] = {"symbol": "missing"}
    elif fault == "bad_op":
        value["expression"] = {"op": "eval", "arg": {"number": 1}}
    elif fault == "bad_power":
        value["expression"] = {"op": "pow", "base": {"symbol": "a"}, "exponent": 100}
    elif fault == "too_many_symbols":
        value["variables"] = [f"p{i}" for i in range(17)]
    else:
        value["expression"] = {"number": True}
    with pytest.raises(ValueError):
        sympy_model.compile_model(value)
