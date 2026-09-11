from __future__ import annotations
from dataclasses import dataclass
import heapq
from .model import MeshNetwork

class NoRouteError(RuntimeError):
    pass

@dataclass(frozen=True)
class Route:
    nodes: tuple[str, ...]
    expected_latency_ms: float

    @property
    def hops(self) -> int:
        return len(self.nodes) - 1

def shortest_reliable_path(network: MeshNetwork, source: str, target: str) -> Route:
    if source == target:
        return Route((source,), 0.0)
    queue: list[tuple[float, tuple[str, ...], str]] = [(0.0, (source,), source)]
    costs: dict[str, float] = {source: 0.0}
    while queue:
        cost, path, node = heapq.heappop(queue)
        if cost != costs.get(node):
            continue
        if node == target:
            return Route(path, cost)
        for link in network.outgoing(node):
            if not link.enabled or link.delivery_probability == 0:
                continue
            next_cost = cost + link.latency_ms / link.delivery_probability
            if next_cost < costs.get(link.target, float("inf")):
                costs[link.target] = next_cost
                heapq.heappush(queue, (next_cost, path + (link.target,), link.target))
    raise NoRouteError(f"no enabled route from {source!r} to {target!r}")
