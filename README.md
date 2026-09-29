# Notations Compute Runtime

**Declare, execute and inspect scientific computations with separate input, execution, result and verification identities.**

[Setup and technical documentation](docs/README.md) · [Complete development reference](DEVELOPMENT_REFERENCE.md) · [Engine interfaces](docs/ENGINE_SEAM.md) · [Research profile](#research-profile) · [Licence](LICENSE)

This is the scientific execution component of Notation Systems. It connects declared workloads to supported engines and retains what was requested and produced. It is not a universal solver or a replacement for the surrounding Terminal and domain-specific instruments.

## Notation Systems

**Frontier Tooling and Instrumentation for Digital Futures.** We develop computational instruments and operational tooling that connect scientific methods, specialized computation and human expertise.

[Notations Systems Terminal](https://github.com/giasonpooni/Notations-Systems-Terminal) owns investigation/session composition and execution history. Specialist repositories own their mathematics. Governed industrial evidence and release remain with ESM/State Ledger. Cartesian Graphics develops interactive worlds, simulation technology and digital IP with separate creative state and approval. [Public positioning](https://github.com/giasonpooni/Notations-Systems-Terminal/blob/b41b84922d4963a9206202029afd1e78b9451f9c/PUBLIC_POSITIONING.md).

## Implemented execution surface

| Surface | Implemented scope and limits |
| --- | --- |
| Specifications and dispatch | Program, configuration and input bindings; checked native execution and result identities, including batches. |
| Scientific workloads | Contract-specific integer pairwise energy, one-dimensional heat diffusion, radius of gyration, periodic-lattice calculations and hardmax attention. |
| Structural inputs | Molecular/crystal representations lowered into supported execution specifications. |
| External engine boundary | GROMACS integration requires the separately installed executable and its declared environment. |
| Verification | Supported proof backends and warrant records apply to particular programs and checked statements—not every workload or physical claim. |
| Instrument exchange | Separate result/verification artifacts; covariance metadata is retained, but this exchange layer does not check numerical covariance validity. |
| Local state compiler | Existing immutable state, Morpho IR and derived projections remain a separately scoped subsystem. Simulation/neural compiler backends documented as interfaces are not implemented engines. |
| Evidence and retrieval | Existing uncertain-evidence packages and deterministic read-only retrieval remain distinct from the local canonical-state compiler. |

See [the complete reference](DEVELOPMENT_REFERENCE.md), [execution architecture](docs/RUST_EXECUTION_ARCHITECTURE.md), [attention workload](docs/TRANSFORMER_ENGINE.md) and [data capability matrix](docs/DATA_CAPABILITIES.md). Contract arithmetic matters: the integer pairwise reference is not automatically equivalent to another engine's floating-point molecular model.

## Languages and acceleration

Python, Julia, Rust and C++ are complementary provider/client choices, not four required stages or guarantees of precision. The separately tracked [native FIR increment #11](https://github.com/giasonpooni/Notations-Compute-Runtime/pull/11) and [NET #71](https://github.com/giasonpooni/Notations-Systems-Terminal/pull/71) expose one C++ kernel through multiple clients; those clients are not independent numerical implementations.

CUDA/GPU support must be established for a particular workload, hardware and revision. Profile validation, compilation, transfers, kernel work and end-to-end latency separately. A binding, language name or successful CPU run is not evidence of GPU acceleration.

## Identity and verification boundaries

A specification names the requested computation; an execution occurrence records a particular attempt; a result records output; a verification record states a separately checked claim. Computed or simulation-declared output is not a physical observation. Successful dispatch does not automatically create evidence, admission or release authority.

Existing `ste.*`, `scout.*`, packages, schemas, local `workbench/` interfaces, build recipes and historical pins remain. The local canonical-state compiler is not promoted to firm-wide authority. NET and specialist providers are extended through their existing interfaces, not absorbed.

## Research profile

**Question:** which execution and representation properties survive composition, implementation changes and reuse?

Use supported numerical specimens to compare contract compliance, reference error, replay identity and failure behavior. Only then compare wall time, memory, transfer cost and qualified device measurements. Shared dependencies can create shared errors; cross-language agreement alone is not independent validation.

The broader programme studies task-conditioned representations, composable measurement chains and resource-efficient investigation. Global minimum representations, automatic optimal backend choice and token/compute savings remain hypotheses until evaluated. [Research protocol](https://github.com/giasonpooni/Notations-Systems-Terminal/blob/b41b84922d4963a9206202029afd1e78b9451f9c/RESEARCH_PROGRAMME.md).

## Running the tests

Consult [setup and verification scope](docs/README.md#releases-and-verification-scope) before running:

```sh
pip install pytest
python3 -m pytest
```

Native/external-engine and proof checks require their documented toolchains, binaries and artifacts. Release checks for derived distributions do not certify the whole runtime. This documentation update does not rerun those checks or publish a release.

## Generating the demo scene

```sh
python3 scripts/generate_sample_scene.py
```

The generated descriptors can be inspected through `renderer/index.html` served over local HTTP. This demonstrates the existing local state/projection subsystem, not a new hosted Terminal or physical-data service.

## Preserved technical reference

The complete prior README is retained **byte-for-byte using its original Git blob** as [DEVELOPMENT_REFERENCE.md](DEVELOPMENT_REFERENCE.md), at the repository root to preserve relative links. It contains the canonical-state specification, Morpho semantics, layouts, examples, limits and historical implementation details. Code, tests, workflows, dependencies and licences are unchanged.

## License

Copyright 2026 Bespoke Polymer Inc. Licensed under the [Apache License, Version 2.0](LICENSE). Existing contributor and third-party notices remain in force. Public-interest and private-IP positioning do not transfer rights or change legal status.
