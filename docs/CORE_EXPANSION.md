# Core expansion: SymPy, Ceres Solver and PyO3

This increment adds three optional specialist boundaries. It does not add
mandatory Python dependencies to SCR, move optimization into NET, or add external
crates to the canonical Rust execution workspace.

## SymPy — symbolic authoring/compiler instrument

instruments/symbolic/sympy_model.py consumes a bounded JSON AST. It never
evaluates Python source or arbitrary SymPy parser strings. The first model is an
exponential calibration residual:

r(a,b,c;x,y) = a * exp(b*x) + c - y.

SymPy 1.14.0 owns simplification, symbolic differentiation and C expression
generation. SCR retains the model identity and generated artifacts. The dedicated
qualification compares its analytic Jacobian to central finite differences.

This is a compiler surface, not evidence that a generated model is physically
correct.

## Ceres Solver — nonlinear least-squares provider

The first provider exposes one operation through the existing native buffer
contract: fit the bounded exponential model to 4..4096 observations. The
residual/Jacobian implementation comes from the generated SymPy header; Ceres
owns iteration and nonlinear least-squares optimization.

The dedicated workflow pins Ceres Solver 2.2.0 at upstream commit
85331393dc0dff09f6fb9903ab0c4bfa3e134b01, builds it separately, and then
builds libscr_ceres.so. The synthetic qualification recovers known parameters
from exact generated observations. This is numerical integration evidence, not
physical calibration, covariance validation, or a claim that every Ceres solver
configuration is qualified.

Ceres remains an external specialist engine. Its license and dependencies are not
copied into SCR's core runtime.

## PyO3 — optional direct Python/Rust bridge

bridges/pyo3-execution is a standalone Cargo workspace so the existing crates
workspace and its dependency discipline remain unchanged. It pins PyO3 0.29.2 and
path-depends on the existing execution-core facade.

The bridge exposes two existing deterministic Rust reference workloads directly to
Python: pairwise integer energy and integer heat diffusion. It does not reimplement
their mathematics. Qualification compares bridge output with independent Python
integer references and verifies that a Rust refusal becomes a Python exception.

This demonstrates a lower-overhead local bridge where appropriate. It does not
replace the language-neutral C ABI, subprocess isolation, or retained execution
semantics, and it is not a real-time latency qualification.

## Why these three fit together

The first composed scientific path is:

bounded symbolic AST -> SymPy residual/Jacobian -> Ceres calibration

while PyO3 proves that existing Rust reference instruments can be presented
directly to Python without moving their algorithms.

Future NET adapters should bind these capabilities as ordinary typed operations.
NET continues to own investigation/composition; SCR and the specialist engines own
the calculations.
