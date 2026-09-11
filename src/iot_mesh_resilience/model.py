from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class Link:
    source: str
    target: str
    delivery_probability: float
    latency_ms: float
    enabled: bool = True

    def __post_init__(self) -> None:
        if not self.source or not self.target:
            raise ValueError("link endpoints must be non-empty")
        if not 0.0 <= self.delivery_probability <= 1.0:
            raise ValueError("delivery_probability must be between 0 and 1")
        if self.latency_ms <= 0:
            raise ValueError("latency_ms must be positive")

@dataclass(frozen=True)
class MeshNetwork:
    links: tuple[Link, ...]
    topology_label: str = "synthetic"

    def outgoing(self, node: str) -> tuple[Link, ...]:
        return tuple(link for link in self.links if link.source == node)
