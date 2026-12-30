import json
from pathlib import Path
import tempfile
import unittest

from iot_mesh_resilience import load_topology, simulate
from iot_mesh_resilience.artifacts import write_artifacts


class TopologyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "mesh.json"
        self.link = {"source": "a", "target": "b", "delivery_probability": 1, "latency_ms": 3.5}

    def load(self, payload):
        self.path.write_text(json.dumps(payload), encoding="utf-8")
        return load_topology(self.path)

    def test_import_preserves_label_and_limits_of_simulation(self):
        reverse = dict(self.link, source="b", target="a", enabled=False, delivery_probability=0)
        mesh = self.load({"topology_label": "synthetic-pair", "links": [self.link, reverse]})
        self.assertFalse(mesh.links[1].enabled)
        self.assertEqual(mesh.links[0].latency_ms, 3.5)
        result = simulate(mesh, "a", "b", packets=2, seed=7)
        write_artifacts(result, self.path.parent)
        manifest = json.loads((self.path.parent / "run_manifest.json").read_text())
        self.assertEqual(manifest["data_source"], "synthetic-pair")
        self.assertIn("not physical", manifest["limitations"])

    def test_missing_link_fields_report_position_and_name(self):
        for key in self.link:
            incomplete = self.link.copy()
            del incomplete[key]
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, rf"links\[1\].*{key}"):
                self.load({"links": [self.link, incomplete]})

    def test_invalid_values(self):
        for key, values in {
            "source": [None, "  "], "target": [1, ""], "enabled": [0, "false"],
            "delivery_probability": [-0.1, 1.1, True, "0.5", float("nan")],
            "latency_ms": [0, -1, True, float("inf")],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, key):
                    self.load({"links": [{**self.link, key: value}]})

    def test_bad_structure_and_duplicate_links(self):
        for payload in [
            [], {}, {"links": {}}, {"links": [1]}, {"links": [], "topology_label": " "},
            {"links": [self.link, self.link]}, {"links": [dict(self.link, enabld=False)]},
        ]:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                self.load(payload)
