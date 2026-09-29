"""Bounded symbolic model compiler backed by SymPy.

The input is a small JSON AST, never Python source and never eval/sympify text.
Outputs are symbolic diagnostics and a C++ header. SymPy owns symbolic algebra;
SCR owns the contract and retained compilation identity.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

SCHEMA = "scr.symbolic-model.v1"
NAME = re.compile(r"[a-z][a-z0-9_]{0,47}$")
MAX_SYMBOLS = 16
MAX_NODES = 256
ALLOWED_UNARY = {"exp", "sin", "cos"}
ALLOWED_NARY = {"add", "mul"}
ALLOWED_BINARY = {"sub", "div"}
ALLOWED_POWERS = set(range(-8, 9))


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def load(path: Path):
    with Path(path).open("rb") as stream:
        raw = stream.read(65537)
    if not 0 < len(raw) <= 65536:
        raise ValueError("Symbolic model exceeds 64 KiB")
    return json.loads(raw, object_pairs_hook=_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def _keys(value, expected):
    if type(value) is not dict or set(value) != set(expected):
        raise ValueError("Unexpected or missing symbolic model fields")


def _name(value):
    if type(value) is not str or NAME.fullmatch(value) is None:
        raise ValueError("Unsafe symbolic identifier")
    return value


def validate(value):
    _keys(value, {"schema", "name", "variables", "inputs", "expression"})
    if value["schema"] != SCHEMA:
        raise ValueError("Unsupported symbolic model schema")
    _name(value["name"])
    for group in ("variables", "inputs"):
        if type(value[group]) is not list or not 1 <= len(value[group]) <= MAX_SYMBOLS:
            raise ValueError("Require 1..16 ordered symbols")
        for item in value[group]:
            _name(item)
        if len(set(value[group])) != len(value[group]):
            raise ValueError("Duplicate symbolic identifier")
    if set(value["variables"]) & set(value["inputs"]):
        raise ValueError("Variables and inputs must be disjoint")
    allowed = set(value["variables"]) | set(value["inputs"])
    count = 0

    def visit(node):
        nonlocal count
        count += 1
        if count > MAX_NODES:
            raise ValueError("Symbolic AST exceeds node budget")
        if type(node) is not dict:
            raise ValueError("Symbolic AST nodes must be objects")
        if set(node) == {"symbol"}:
            if node["symbol"] not in allowed:
                raise ValueError("Unknown symbolic identifier")
            return
        if set(node) == {"number"}:
            number = node["number"]
            if type(number) not in (int, float) or not (-1e12 <= number <= 1e12):
                raise ValueError("Invalid bounded symbolic literal")
            return
        op = node.get("op")
        if op in ALLOWED_NARY and set(node) == {"op", "args"}:
            args = node["args"]
            if type(args) is not list or not 2 <= len(args) <= 16:
                raise ValueError("N-ary symbolic operation needs 2..16 arguments")
            for arg in args:
                visit(arg)
            return
        if op in ALLOWED_BINARY and set(node) == {"op", "left", "right"}:
            visit(node["left"])
            visit(node["right"])
            return
        if op in ALLOWED_UNARY and set(node) == {"op", "arg"}:
            visit(node["arg"])
            return
        if op == "pow" and set(node) == {"op", "base", "exponent"}:
            if type(node["exponent"]) is not int or node["exponent"] not in ALLOWED_POWERS:
                raise ValueError("Power must be a bounded integer")
            visit(node["base"])
            return
        raise ValueError("Unsupported symbolic AST node")

    visit(value["expression"])
    return value


def _expr(node, symbols, sp):
    if "symbol" in node:
        return symbols[node["symbol"]]
    if "number" in node:
        return sp.Integer(node["number"]) if type(node["number"]) is int else sp.Float(repr(node["number"]))
    op = node["op"]
    if op == "add":
        return sp.Add(*[_expr(arg, symbols, sp) for arg in node["args"]], evaluate=True)
    if op == "mul":
        return sp.Mul(*[_expr(arg, symbols, sp) for arg in node["args"]], evaluate=True)
    if op == "sub":
        return _expr(node["left"], symbols, sp) - _expr(node["right"], symbols, sp)
    if op == "div":
        return _expr(node["left"], symbols, sp) / _expr(node["right"], symbols, sp)
    if op == "pow":
        return _expr(node["base"], symbols, sp) ** node["exponent"]
    return getattr(sp, op)(_expr(node["arg"], symbols, sp))


def _cpp(expression, sp):
    code = sp.ccode(expression, standard="C99")
    return re.sub(r"\b(exp|sin|cos|pow)\(", r"std::\1(", code)


def compile_model(value):
    validate(value)
    import sympy as sp

    ordered = value["variables"] + value["inputs"]
    symbols = {name: sp.Symbol(name, real=True) for name in ordered}
    expression = sp.simplify(_expr(value["expression"], symbols, sp))
    jacobian = [sp.simplify(sp.diff(expression, symbols[name])) for name in value["variables"]]
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    digest = hashlib.sha256(canonical).hexdigest()
    args = ", ".join("double " + name for name in ordered)
    rows = [
        "/* Generated by SCR bounded SymPy compiler. */",
        "#pragma once",
        "#include <cmath>",
        f'#define SCR_SYMBOLIC_MODEL_SHA256 "{digest}"',
        f"inline double scr_symbolic_residual({args}) {{",
        f"  return {_cpp(expression, sp)};",
        "}",
        f"inline void scr_symbolic_jacobian({args}, double* out) {{",
    ]
    for index, derivative in enumerate(jacobian):
        rows.append(f"  out[{index}] = {_cpp(derivative, sp)};")
    rows += ["}", ""]
    report = {
        "schema": "scr.symbolic-compilation.v1",
        "model": value["name"],
        "model_sha256": "sha256:" + digest,
        "sympy_version": sp.__version__,
        "ordered_arguments": ordered,
        "variables": list(value["variables"]),
        "inputs": list(value["inputs"]),
        "expression_srepr": sp.srepr(expression),
        "jacobian_srepr": [sp.srepr(item) for item in jacobian],
        "expression_ccode": _cpp(expression, sp),
        "jacobian_ccode": [_cpp(item, sp) for item in jacobian],
        "claims": {
            "source_translation": "bounded_json_ast_to_symbolic_and_cpp_expression",
            "arbitrary_python_execution": False,
            "numerical_verification": "not_established_by_symbolic_compilation",
        },
    }
    return report, "\n".join(rows), expression, jacobian, symbols


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    value = load(args.model)
    report, header, _, _, _ = compile_model(value)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "model.canonical.json").write_text(
        json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    (args.output_dir / "model-report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (args.output_dir / "exponential_model.h").write_text(header, encoding="utf-8")


if __name__ == "__main__":
    main()
