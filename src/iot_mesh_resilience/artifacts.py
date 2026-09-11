from __future__ import annotations
import json
from pathlib import Path
from .simulator import SimulationResult

def write_artifacts(result: SimulationResult, output: str | Path) -> None:
    directory = Path(output); directory.mkdir(parents=True, exist_ok=True)
    (directory / "summary.json").write_text(json.dumps(result.summary(), indent=2) + "\n")
    manifest = {"data_source": result.topology_label, "seed": result.seed, "limitations": "Synthetic simulation output is not physical network performance evidence."}
    (directory / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
