# License scope and separately governed components

This repository contains components with different licensing declarations.
It has no single repository-wide open-source license declaration. A
repository-wide ownership or relicensing claim must not be inferred from
its visibility, package names or this policy.

## Existing declarations

- `release/canonical_state/template/` and
  `release/provenance_pool/template/` contain Apache-2.0 licenses,
  notices and distribution metadata. `docs/OPEN_SOURCE_RELEASE.md`
  describes the corresponding derived distributions and source scope.
  Preserve those existing declarations and any resulting grants.
- `crates/Cargo.toml` declares MIT for its workspace packages; the nine
  inheriting execution crates retain that declaration. This policy does
  not change it or withdraw any previously granted permissions.
- `renderer/vendor/three.module.js` is separately maintained Three.js
  r160, with its own MIT copyright and license terms. Preserve its
  original author notices; it is not first-party proprietary material.
- The `nexus-linker.x` files under `zk/guest-heat-nexus/` and
  `zk/guest-pairwise-nexus/` are identified by their Cargo manifests as
  verbatim copies from Nexus SDK. They require their exact upstream
  terms and are excluded from any first-party relicensing declaration.
- Other dependencies and external source material retain their own
  terms. This policy neither substitutes for a missing upstream license
  nor supplies a permission that an upstream author did not grant.

## Mixed scope requiring boundary review

This repository combines operational packages and numerical components.
This policy makes no repository-wide license or visibility determination.

- Original operational packages are candidates for private, proprietary
  development only where the applicable rights holder has authority.
- Bounded numerical kernels are candidates for MPL-2.0 after their file
  boundary, ownership and dependency obligations have been reviewed.
- Existing Apache-2.0 distributions, MIT workspace declarations,
  third-party components and earlier grants retain their separate terms.

Neither candidate profile is asserted over the whole repository. The
root package metadata remains without a new license assertion until a
specific distribution's scope and authority support one. This policy
does not change the repository's current public visibility; any future
visibility decision remains separate and follows the boundary review.
