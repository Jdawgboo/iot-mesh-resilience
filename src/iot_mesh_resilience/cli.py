from __future__ import annotations
import argparse
from typing import Sequence
from .artifacts import write_artifacts
from .model import Link, MeshNetwork
from .simulator import simulate

def demo_network() -> MeshNetwork:
    return MeshNetwork((
        Link("sensor-a", "relay-a", 0.99, 4),
        Link("relay-a", "gateway", 0.98, 4),
        Link("sensor-a", "relay-b", 0.92, 6),
        Link("relay-b", "gateway", 0.96, 6),
        Link("sensor-b", "relay-b", 0.97, 5),
    ), "synthetic")

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(); commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("demo"); demo.add_argument("--out", required=True); demo.add_argument("--packets", type=int, default=100); demo.add_argument("--seed", type=int, default=17)
    args = parser.parse_args(argv)
    result = simulate(demo_network(), "sensor-a", "gateway", args.packets, args.seed)
    write_artifacts(result, args.out)
    print(result.summary())
    return 0
