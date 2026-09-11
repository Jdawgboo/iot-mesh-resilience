from __future__ import annotations
from dataclasses import dataclass
import random
from .model import Link, MeshNetwork
from .router import NoRouteError, Route, shortest_reliable_path

@dataclass(frozen=True)
class PacketResult:
    delivered: bool
    route: tuple[str, ...]
    latency_ms: float
    drop_reason: str | None = None

@dataclass(frozen=True)
class SimulationResult:
    packets: tuple[PacketResult, ...]
    seed: int
    topology_label: str

    def summary(self) -> dict[str, float | int]:
        delivered = [packet for packet in self.packets if packet.delivered]
        total = len(self.packets)
        return {
            "packets": total,
            "delivered": len(delivered),
            "dropped": total - len(delivered),
            "delivery_rate": len(delivered) / total if total else 0.0,
            "mean_latency_ms": sum(packet.latency_ms for packet in delivered) / len(delivered) if delivered else 0.0,
            "mean_hops": sum(len(packet.route) - 1 for packet in delivered) / len(delivered) if delivered else 0.0,
        }

def _route_links(network: MeshNetwork, route: Route) -> tuple[Link, ...]:
    links: list[Link] = []
    for source, target in zip(route.nodes, route.nodes[1:]):
        links.append(next(link for link in network.outgoing(source) if link.target == target and link.enabled))
    return tuple(links)

def simulate(network: MeshNetwork, source: str, target: str, packets: int, seed: int = 17) -> SimulationResult:
    if packets < 0:
        raise ValueError("packets must be non-negative")
    generator = random.Random(seed)
    results: list[PacketResult] = []
    for _ in range(packets):
        try:
            route = shortest_reliable_path(network, source, target)
        except NoRouteError:
            results.append(PacketResult(False, (), 0.0, "no_route"))
            continue
        elapsed = 0.0
        for link in _route_links(network, route):
            elapsed += link.latency_ms
            if generator.random() > link.delivery_probability:
                results.append(PacketResult(False, route.nodes, elapsed, f"link_failed:{link.source}->{link.target}"))
                break
        else:
            results.append(PacketResult(True, route.nodes, elapsed))
    return SimulationResult(tuple(results), seed, network.topology_label)
