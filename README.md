# GRACE-1 × KENTA hook sandbox

Experimental **validation-hook** sandbox originally living at
`examples/grace1_kenta_hook` in Jean-Guillaume Nardi's KENTA tree. Packaged here
so the stub, YAML dials, and discovery runner are easy to reproduce.

**This is not** the official GRACE-1 v4 simulator (4×4 lattices, SDKP, 900-event
paper protocol). It is a minimal folded-consciousness stub that shows where an
external KENTA-style validation can attach **without** mixing rule logic into a
simulator core.

## What runs standalone (this repo)

| Script | Role |
|--------|------|
| `folded_consciousness_kenta_demo.py` | Fake lattices + optional YAML validation hook |
| `emergence_validation.yaml` | Strict rules (`anomalie_high` → invalid) |
| `emergence_validation_relaxed.yaml` | Permissive dial |
| `creative_pressure_v3.yaml` | Creative-pressure v3 rule set |
| `kenta_experiment_runner.py` | A/B: baseline vs creative v3 (8 chips × 1200 × 5 seeds) |
| `kenta_dna_vocab_report.py` | Reproducible grid-DNA + Jaccard vocab overlap |
| `kenta_discovery_summary.txt` | Recorded A/B summary (reproduced bit-identical here) |

```bash
python -m pip install -r requirements.txt
python folded_consciousness_kenta_demo.py
KENTA_HOOK_VALIDATION=1 EMERGENCE_VALIDATION_ADN="$(pwd)/emergence_validation.yaml" \
  python folded_consciousness_kenta_demo.py
python kenta_dna_vocab_report.py --seed-a 42 --seed-b 7 --n-events 300
python kenta_experiment_runner.py   # writes kenta_discovery_summary.txt
```

## Genesis 2026 bridge

`genesis_2026_metabolique.py` imports Jean's
`kabuto_adapter_swarm_tqnm` (`traduire_swarm`). A **minimal** slice is vendored
at `vendor/kenta-minimal/` so the default path runs without a full KENTA tree:

```bash
python genesis_2026_metabolique.py --cycles 20
# reproduces examples/results/genesis_2026_20_cycles.jsonl (C/S/etat bit-identical)
```

`--physiology` and `--vibrer-every` still need a fuller KENTA (real meridiens +
`toile_collective`); the vendored meridiens file is an explicit stub.

Example transcripts: `examples/results/`. Narrative map: `GENESIS_2026_CARTE.md`.
Original French notes: `README_HOOK.md`.

## Honest bound

- Changing external validation **changes the dynamics** — a new hypothesis, not a
  correction of the published GRACE-1 model.
- Absolute grounded counts are stub/seed dependent; compare **relative** baseline
  vs hook+YAML effects.
- Paper Table 1 / figures need `grace1_v4_full.py`, not this stub.
- Bytecode `.pyc` from the upload was dropped; source is authoritative.

## License

Business Source License 1.1. Licensor: Soulshine. Non-production use is free; production use requires a commercial license from the Licensor. On 2030-12-25 the work converts to the Apache License, Version 2.0. Copies published before 2026-12-25 remain available under Apache-2.0 as published.
See `LICENSE`, `NOTICE`, `LICENSE.md`. Soulshine packaging;
KENTA collaboration credited in `NOTICE`.
