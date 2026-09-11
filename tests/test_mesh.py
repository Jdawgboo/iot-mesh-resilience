from pathlib import Path
import tempfile
import unittest
from iot_mesh_resilience.artifacts import write_artifacts
from iot_mesh_resilience.cli import main
from iot_mesh_resilience.model import Link, MeshNetwork
from iot_mesh_resilience.router import NoRouteError, shortest_reliable_path
from iot_mesh_resilience.simulator import simulate

class MeshTests(unittest.TestCase):
    def setUp(self) -> None:
        self.network = MeshNetwork((
            Link("sensor", "relay", 0.99, 3),
            Link("relay", "gateway", 0.99, 3),
            Link("sensor", "gateway", 0.9, 10),
        ))

    def test_prefers_expected_latency_and_reroutes_when_relay_fails(self) -> None:
        self.assertEqual(shortest_reliable_path(self.network, "sensor", "gateway").nodes, ("sensor", "relay", "gateway"))
        failed_relay = MeshNetwork((Link("sensor", "relay", 0.99, 3, False), Link("relay", "gateway", 0.99, 3, False), Link("sensor", "gateway", 0.9, 10)))
        self.assertEqual(shortest_reliable_path(failed_relay, "sensor", "gateway").nodes, ("sensor", "gateway"))

    def test_simulation_is_seeded_and_reports_no_route(self) -> None:
        first = simulate(self.network, "sensor", "gateway", 8, seed=7)
        self.assertEqual(first, simulate(self.network, "sensor", "gateway", 8, seed=7))
        blocked = MeshNetwork((Link("sensor", "gateway", 0.9, 10, False),))
        self.assertEqual(simulate(blocked, "sensor", "gateway", 1).packets[0].drop_reason, "no_route")
        with self.assertRaises(NoRouteError):
            shortest_reliable_path(blocked, "sensor", "gateway")

    def test_artifacts_and_cli(self) -> None:
        result = simulate(self.network, "sensor", "gateway", 2)
        with tempfile.TemporaryDirectory() as output:
            write_artifacts(result, output)
            self.assertTrue((Path(output) / "summary.json").exists())
            self.assertEqual(main(["demo", "--out", output, "--packets", "2"]), 0)

if __name__ == "__main__":
    unittest.main()
