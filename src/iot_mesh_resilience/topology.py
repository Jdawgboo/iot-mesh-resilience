"""Read explicitly labelled synthetic mesh topologies from JSON."""

import json
import math
from pathlib import Path

from .model import Link, MeshNetwork


def _link(item: object) -> Link:
    if not isinstance(item, dict):
        raise ValueError("expected a link object")
    required = {"source", "target", "delivery_probability", "latency_ms"}
    missing = required - item.keys()
    if missing:
        raise ValueError(f"missing {', '.join(sorted(missing))}")
    extra = item.keys() - required - {"enabled"}
    if extra:
        raise ValueError(f"unexpected fields: {', '.join(sorted(extra))}")

    for field in ("source", "target"):
        if not isinstance(item[field], str) or not item[field].strip():
            raise ValueError(f"{field} must be a non-empty string")
    for field in ("delivery_probability", "latency_ms"):
        value = item[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field} must be a number")
        try:
            finite = math.isfinite(value)
        except OverflowError:
            finite = False
        if not finite:
            raise ValueError(f"{field} must be finite")
    if not isinstance(item.get("enabled", True), bool):
        raise ValueError("enabled must be a boolean")
    return Link(**item)


def load_topology(path: str | Path) -> MeshNetwork:
    """Load a network; invalid link errors include the zero-based array index."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("links"), list):
        raise ValueError("expected an object containing a links array")
    extra = data.keys() - {"links", "topology_label"}
    if extra:
        raise ValueError(f"unexpected fields: {', '.join(sorted(extra))}")
    label = data.get("topology_label", "synthetic")
    if not isinstance(label, str) or not label.strip():
        raise ValueError("topology_label must be a non-empty string")

    links = []
    endpoints = set()
    for index, item in enumerate(data["links"]):
        try:
            link = _link(item)
        except ValueError as exc:
            raise ValueError(f"links[{index}]: {exc}") from exc
        # Routes identify hops by endpoints, not by an individual parallel link.
        pair = (link.source, link.target)
        if pair in endpoints:
            raise ValueError(f"links[{index}]: duplicate directed link {pair}")
        endpoints.add(pair)
        links.append(link)
    return MeshNetwork(tuple(links), label)
