#!/usr/bin/env python3
"""
Runner d'expériences A/B — baseline vs règles YAML externes (hook KENTA sur la démo folded).

Code transmis par l'équipe Rusty / Grok (« kenta_experiment_runner_for_jean ») ; intégré ici
avec correctif : importlib.reload du module démo **avant chaque configuration** pour vider
_ADN_CACHE (sinon le fichier YAML de la passe précédente peut rester en mémoire).

Usage (depuis ce dossier) :

    cd examples/grace1_kenta_hook
    python3 kenta_experiment_runner.py

Résumé écrit à côté du script : kenta_discovery_summary.txt
"""
from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

_HOOK = Path(__file__).resolve().parent
if str(_HOOK) not in sys.path:
    sys.path.insert(0, str(_HOOK))


def _load_run_simulation():
    import folded_consciousness_kenta_demo as fcd

    importlib.reload(fcd)
    return fcd.run_simulation


def run_experiment(
    config_name: str,
    n_chips: int,
    n_events: int,
    seeds: list[int],
    *,
    kenta_validation: bool = False,
    rules_file: str | None = None,
) -> list[str]:
    run_simulation = _load_run_simulation()
    print(f"\n=== {config_name.upper()} ===")
    results: list[str] = []
    rules_path = Path(rules_file).resolve() if rules_file else None
    for seed in seeds:
        env_backup = dict(os.environ)
        try:
            if kenta_validation and rules_path is not None:
                os.environ["KENTA_HOOK_VALIDATION"] = "1"
                os.environ["EMERGENCE_VALIDATION_ADN"] = str(rules_path)
            else:
                os.environ.pop("KENTA_HOOK_VALIDATION", None)
                os.environ.pop("EMERGENCE_VALIDATION_ADN", None)

            fold = run_simulation(n_chips=n_chips, n_events=n_events, seed=seed)
            grounded = len(fold.grounded_symbols)
            coherence = fold.coherence
            rejets = fold.validation_rejets
            line = f"Seed {seed}: Grounded={grounded} | Coherence={coherence:.4f} | Rejets={rejets}"
            print("  " + line)
            results.append(line)
        finally:
            os.environ.clear()
            os.environ.update(env_backup)
    return results


def main() -> int:
    print("=== KENTA HOOK DISCOVERY RUNNER ===")
    print("n_chips=8 | n_events=1200 | 5 seeds per config")
    print("Testing: Baseline (no KENTA) vs Creative Pressure v3\n")

    seeds = [42, 43, 44, 45, 46]
    creative_yaml = _HOOK / "creative_pressure_v3.yaml"

    baseline_results = run_experiment("BASELINE (KENTA OFF)", 8, 1200, seeds, kenta_validation=False)
    creative_results = run_experiment(
        "CREATIVE_PRESSURE_V3 (KENTA ON)",
        8,
        1200,
        seeds,
        kenta_validation=True,
        rules_file=str(creative_yaml),
    )

    summary = _HOOK / "kenta_discovery_summary.txt"
    with open(summary, "w", encoding="utf-8") as f:
        f.write("KENTA DISCOVERY SUMMARY — runner intégré examples/grace1_kenta_hook\n")
        f.write(f"Config: 8 chips, 1200 events, seeds {seeds}\n\n")
        f.write("BASELINE RESULTS:\n" + "\n".join(baseline_results) + "\n\n")
        f.write("CREATIVE V3 RESULTS:\n" + "\n".join(creative_results) + "\n\n")
        f.write(
            "Note: chiffres dépendent du stub numpy / seeds ; comparer surtout l’effet relatif "
            "baseline vs hook + YAML, pas des absolus « papier GRACE-1 ».\n"
        )

    print(f"\nRésumé : {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
