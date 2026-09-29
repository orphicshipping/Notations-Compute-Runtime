# Validated numerics instrument

This is an optional Julia specialist instrument. NET/SCR do not reimplement
interval arithmetic or root isolation, and the default Python/Rust runtimes gain no
Julia dependency.

The first profile pins:

- IntervalArithmetic.jl 1.0.12
- IntervalRootFinding.jl 0.7.2
- Julia 1.10.x; the dedicated CI selects Julia 1.10.12

The current packages are intentionally narrower than the full JuliaIntervals
ecosystem. IntervalLinearAlgebra, TaylorModels and IntervalConstraintProgramming
remain future instruments with their own qualification scopes. In particular,
TaylorModels 0.12 changed the validated-integration interface in 2026 and should
not be silently treated as the same contract as earlier releases.

## Operations

runner.jl exposes two bounded subprocess operations:

- enclose_quadratic a b c lo hi
- roots_quadratic a b c lo hi

Inputs are finite binary64 values with magnitude <= 1e12. The interval contract
therefore encloses the real values represented by those Float64 endpoints; it does
not claim to recover an intended decimal value before binary conversion.

enclose_quadratic evaluates a*x^2+b*x+c over the supplied interval using
IntervalArithmetic outward-rounded interval operations.

roots_quadratic uses IntervalRootFinding Newton contraction with an explicit
derivative, a fixed absolute tolerance and iteration budget. Returned :unique
regions carry the package's uniqueness guarantee; :unknown means no such
guarantee. Regions not returned by the all-roots search are excluded under the
package's stated algorithm/contract.

The subprocess uses a fixed installed script. Inputs cannot supply Julia source,
package names, filesystem paths or arbitrary functions.

## Qualification

The dedicated workflow verifies an interval enclosure, one unique enclosure of
sqrt(2), the two unique roots of x^2-1 over [-2,2], and a root-free quadratic.
It retains the resolved Julia Manifest, executable identity, source and output
report.

This is validated numerical evidence for those bounded operations, not:

- proof that an arbitrary engineering model is correct,
- sensor calibration or measurement uncertainty,
- a general theorem prover,
- formal verification of Julia itself or the host CPU,
- an endorsement of every package in JuliaIntervals.

The intended NET operation family is:

validated.enclose.v1
validated.roots.v1

with specialist mathematics remaining in this Julia process and NET retaining
investigation context, execution identity and result provenance.
