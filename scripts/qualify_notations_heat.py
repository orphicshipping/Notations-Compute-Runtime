"""Run Notations' unchanged pinned heat gate inside private SCR's own CI.

No private code, credential, or proof artifact is uploaded to the public terminal.
No PR-controlled ref, environment secret or cross-repository token is accepted.
"""
from __future__ import annotations
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

SCR = "a59aba283b0304faeeb3e5d305087e7709e171ca"
SP1 = "b38b61209e45e969289e70d5cf79dc763460bc41"
TERMINAL = "4a64549c64fb734135c8fc6c464f907e83d3da87"
ARCHIVE_SHA = "12c94435d41bfe4e20131bbcce40b35abd32270ad792befc653af4e3fabc192f"
ELF_SHA = "a14e3750da7e221d31842bd6cf983fcc8c0f530b2811537e2a9a9fe803dacf82"
RECIPE = "6e5d1687bcc55243d712553a2b7768b6c587a76418bb48a7a2c44224470d423d"


def call(args, **kwargs):
    return subprocess.run([str(a) for a in args], check=True, timeout=kwargs.pop("timeout", 300), **kwargs)


def git(path, *args):
    return call(["git", "--no-replace-objects", "-c", "core.autocrlf=false", "-C", path, *args], capture_output=True).stdout


def main():
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve()
    stack, terminal = workspace / "stack", workspace / "terminal"
    scr, upstream = stack / "scr", stack / "notationsystems/SP1-zero-knowledge-virtual-machine"
    out = workspace / "driver/results/private-heat"
    out.mkdir(parents=True, exist_ok=False)
    report = {"status": "failed", "stage": "preflight", "cryptographic_verification": "not_performed",
              "scr_revision": SCR, "terminal_revision": TERMINAL, "sp1_revision": SP1,
              "artifact_visibility": "private_repository", "host_build_attestation": "not_performed"}
    try:
        if git(terminal, "rev-parse", "HEAD").decode().strip() != TERMINAL:
            raise ValueError("Unexpected terminal revision")
        git(terminal, "diff", "--exit-code", "HEAD", "--")
        sys.path.insert(0, str(terminal / "scripts"))
        from check_proved_heat import source_identity, SCR_TREE, SP1_TREE, REQUIRED_NATIVE_TESTS
        if len(REQUIRED_NATIVE_TESTS) != 5:
            raise ValueError("Require all five reviewed real-proof obligations")
        source_identity(scr, SCR, SCR_TREE)
        memory = {k: int(v.split()[0])*1024 for k,v in (line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines())}
        report["available_memory_bytes"] = memory["MemAvailable"]
        report["free_disk_bytes"] = shutil.disk_usage(workspace).free
        if report["available_memory_bytes"] < 7*1024**3 or report["free_disk_bytes"] < 20*1024**3:
            raise ValueError("Native gate requires 7 GiB available RAM and 20 GiB disk; no fallback")
        report["stage"] = "upstream_checkout"
        upstream.parent.mkdir(parents=True, exist_ok=True)
        call(["git", "-c", "core.autocrlf=false", "clone", "--no-checkout", "https://github.com/succinctlabs/sp1.git", upstream])
        git(upstream, "checkout", "--detach", SP1)
        source_identity(upstream, SP1, SP1_TREE)
        report["stage"] = "compiler"
        archive = stack / "succinct.tar.gz"
        call(["curl", "--fail", "--location", "--retry", "3", "--output", archive,
              "https://github.com/succinctlabs/rust/releases/download/succinct-1.94.0-64bit/rust-toolchain-x86_64-unknown-linux-gnu.tar.gz"], timeout=900)
        with archive.open("rb") as stream:
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
        if checksum != ARCHIVE_SHA:
            raise ValueError("Compiler archive digest mismatch")
        compiler = stack / "compiler"; compiler.mkdir()
        call(["tar", "-xzf", archive, "-C", compiler], timeout=900)
        call(["rustup", "toolchain", "link", "succinct", compiler])
        report["stage"] = "registered_guest_build"
        sys.path.insert(0, str(scr))
        from execution.build import load_recipe, verify_build
        recipe = load_recipe(scr / "zk/recipes/sp1-heat.recipe")
        if recipe.identity() != RECIPE:
            raise ValueError("Recipe identity mismatch")
        artifact = verify_build(recipe, ELF_SHA, repo_root=scr)
        artifacts = stack / "artifacts"; artifacts.mkdir()
        guest = artifacts / "sp1-heat.elf"; shutil.copyfile(artifact.elf_path, guest)
        (out / "build.json").write_text(json.dumps(dataclasses.asdict(artifact), indent=2)+"\n")
        report["stage"] = "host_build"
        call(["cargo", "+1.94.0", "build", "--release", "--locked", "--offline", "--manifest-path", scr/"crates/Cargo.toml", "--target-dir", stack/"native-target", "-p", "execution-cli"], timeout=1800)
        call(["cargo", "+1.94.0", "build", "--release", "--locked", "--manifest-path", scr/"zk/Cargo.toml", "--target-dir", stack/"proof-target", "-p", "sp1-adapter", "--bin", "sp1-host"], timeout=5400)
        report["stage"] = "source_recheck"
        source_identity(scr, SCR, SCR_TREE)
        git(upstream, "diff", "--exit-code", "HEAD", "--")
        clean = stack / "sp1-reference"
        call(["git", "-c", "core.autocrlf=false", "clone", "--no-checkout", "--no-hardlinks", upstream, clean])
        git(clean, "checkout", "--detach", SP1)
        source_identity(clean, SP1, SP1_TREE)
        for entry in git(clean, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
            if not entry: continue
            metadata, name = entry.split(b"\t",1); mode, kind, _ = metadata.decode("ascii").split()
            if kind == "commit" and mode == "160000": continue
            actual, expected = upstream / os.fsdecode(name), clean / os.fsdecode(name)
            if actual.is_symlink() != expected.is_symlink(): raise ValueError("Tracked source type changed")
            a = os.fsencode(os.readlink(actual)) if actual.is_symlink() else actual.read_bytes()
            b = os.fsencode(os.readlink(expected)) if expected.is_symlink() else expected.read_bytes()
            if a != b or (mode != "120000" and bool(actual.stat().st_mode & 0o111) != (mode == "100755")):
                raise ValueError("Tracked SP1 source bytes or mode changed")
        report["stage"] = "real_proof_gate"
        call([sys.executable, terminal/"scripts/check_proved_heat.py", "--scr-repo", scr,
              "--sp1-repo", clean, "--engine", stack/"native-target/release/execution-cli",
              "--prover", stack/"proof-target/release/sp1-host", "--guest", guest,
              "--output-dir", out/"gate"], cwd=terminal, timeout=7500)
        result = json.loads((out/"gate/gate.json").read_text())
        if result.get("status") != "passed": raise ValueError("Gate did not report success")
        report.update(status="passed", stage="complete", cryptographic_verification="performed_by_existing_native_gate")
    except Exception as exc:
        report["error_type"] = type(exc).__name__
        raise
    finally:
        (out/"driver.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    main()
