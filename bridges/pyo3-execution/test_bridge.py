import argparse
import importlib.util
from pathlib import Path


def load(path):
    spec = importlib.util.spec_from_file_location("scr_execution_bridge", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reference_pairwise(positions):
    total = 0
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            r2 = sum((positions[i][k] - positions[j][k]) ** 2 for k in range(3))
            if r2 == 0:
                raise ValueError
            total += (1 << 80) // (r2 * r2) - (1 << 40) // r2
    return total


def reference_heat(steps, values):
    current = list(values)
    for _ in range(steps):
        nxt = list(current)
        for i in range(1, len(current) - 1):
            delta = current[i-1] - 2*current[i] + current[i+1]
            quarter = abs(delta) // 4
            if delta < 0:
                quarter = -quarter
            nxt[i] = current[i] + quarter
        current = nxt
    return current


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", type=Path, required=True)
    args = parser.parse_args()
    bridge = load(args.module)

    cases = [
        [(0,0,0),(4,0,0),(0,7,0)],
        [(2,3,4),(11,-5,9)],
        [(-100,20,7),(45,61,-3),(22,-80,14),(8,9,10)],
    ]
    for positions in cases:
        assert bridge.pairwise_energy(positions) == reference_pairwise(positions)
    for steps, values in [(1,[0,100,0]), (12,[0,500,900,500,0]), (50,[5,9,20,9,5])]:
        assert bridge.heat_diffusion(steps, values) == reference_heat(steps, values)
    assert "pairwise-energy-kernel.v1" in bridge.pairwise_descriptor()

    try:
        bridge.pairwise_energy([(1,1,1),(1,1,1)])
    except ValueError:
        pass
    else:
        raise AssertionError("Rust workload refusal did not cross the PyO3 boundary")
    print("PyO3 bridge qualification passed: 3 pairwise + 3 heat cases + refusal")


if __name__ == "__main__":
    main()
