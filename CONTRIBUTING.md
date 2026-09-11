# Contributing

## Run checks

```bash
python -m unittest discover -s tests -v
```

## Contribution rules

- Keep the standard-library-only core lightweight and reproducible.
- State the physical or protocol assumption behind every new probability, latency, or energy model.
- Label synthetic inputs and never present simulation output as field evidence.
- Add deterministic tests for route selection, failures, and artifacts.
- Do not commit device identifiers, location traces, secrets, or unlicensed network data.

## Good first contributions

Start with a roadmap item and keep the change focused. A topology importer, metric, or visualization should retain the existing explicit-assumption model.
