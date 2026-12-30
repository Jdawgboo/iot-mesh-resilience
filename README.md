# IoT Mesh Resilience Simulator

A deterministic Python simulator for reasoning about IoT mesh routing under unreliable links and node-path failures.

It models directed links, delivery probabilities, latency-aware routing, per-hop packet loss, rerouting when links are disabled, and reproducible run artifacts.

> **Evidence policy:** The built-in topology and radio probabilities are synthetic engineering fixtures. Delivery-rate and latency values from the demo verify simulator behavior only; they are **not** claims about a physical deployment, LoRa/Zigbee/Thread performance, energy use, or production reliability.

## Why this exists

IoT prototypes often demonstrate the happy path but do not make route choice, link assumptions, and failure behavior inspectable. This project makes those assumptions explicit and testable before hardware trials.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
python -m pip install -e .
iot-mesh-sim demo --out runs/demo --packets 100 --seed 17
```

The command writes:

- `summary.json`: delivery, drop, latency, and hop metrics
- `run_manifest.json`: seed, topology label, and simulation limitations

## Import a synthetic topology

Save a UTF-8 JSON object as `pair.json`:

```json
{
  "topology_label": "synthetic-pair",
  "links": [
    {"source": "a", "target": "b", "delivery_probability": 1, "latency_ms": 3.5}
  ]
}
```

```python
from iot_mesh_resilience import load_topology, simulate
from iot_mesh_resilience.artifacts import write_artifacts

network = load_topology("pair.json")
write_artifacts(simulate(network, "a", "b", packets=10), "runs/pair")
```

Each directed pair must be unique. Use non-blank endpoint names, a probability
from 0 to 1 inclusive and a positive latency in milliseconds. Both numbers
must be finite. The optional boolean `enabled` defaults to true. Unsupported
fields are rejected; link errors include a zero-based index.

The label defaults to `synthetic` and appears as `data_source` in the run
manifest. A label describes the input, not a calibration: in this example
every transmission succeeds and takes 3.5 ms by assumption, not measurement.

## Model

Each directed link has:

- `delivery_probability` — probability a single transmission succeeds
- `latency_ms` — latency charged for one attempted hop
- `enabled` — whether routing may use the link

The router chooses a minimum expected-latency route using `latency_ms / delivery_probability`. Simulation re-evaluates the route for each packet, so a disabled relay causes a deterministic reroute when an alternate route exists.

See [docs/modeling.md](docs/modeling.md) for assumptions and limits.

## Engineering guarantees

- No route is selected through disabled or zero-probability links.
- Packet runs reproduce exactly for the same seed and topology.
- Failure and rerouting behavior is covered by CPU-only tests and CI.
- Machine-readable artifacts record that the data source is synthetic.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [ROADMAP.md](ROADMAP.md). Good extensions include protocol-specific link models, energy accounting, and visual replay—provided their assumptions are documented.

## Scope limits

This is a planning and testing simulator, not a digital twin or a protocol certification tool. It does not model RF interference, duty-cycle law, MAC contention, firmware behavior, battery chemistry, security attacks, or real radio range without a calibrated extension.

## License

MIT — see [LICENSE](LICENSE).
