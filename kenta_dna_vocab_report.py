#!/usr/bin/env python3
"""
Rapport reproductible : « digital DNA » (grille initiale par chip) + chevauchement du vocabulaire
groundé entre deux runs (même params, seeds différents).

But : remplacer les pourcentages narratifs par des chiffres issus du stub
`folded_consciousness_kenta_demo.py` — sans toucher au core KENTA.

Usage :

    cd examples/grace1_kenta_hook
    python3 kenta_dna_vocab_report.py
    python3 kenta_dna_vocab_report.py --seed-a 42 --seed-b 7 --n-events 300
"""
from __future__ import annotations

import argparse
import importlib
import os
import sys
from pathlib import Path

_HOOK = Path(__file__).resolve().parent
if str(_HOOK) not in sys.path:
    sys.path.insert(0, str(_HOOK))


def _load_demo():
    import folded_consciousness_kenta_demo as fcd

    importlib.reload(fcd)
    return fcd


def _format_lattice_rows(state, max_rows: int = 10) -> list[str]:
    rows = []
    for r in range(min(max_rows, state.shape[0])):
        rows.append(" ".join(str(int(x)) for x in state[r, :]))
    return rows


def _print_dna_banner(fcd, sim_seed: int, n_chips_show: int, lattice_rows: int) -> None:
    print(f"\n--- Digital DNA (simulation seed={sim_seed}) — chips 0..{n_chips_show - 1} ---")
    print("(Chaque chip i utilise lattice seed = sim_seed + i, cf. Chip.__init__)\n")
    for chip_id in range(n_chips_show):
        chip = fcd.Chip(chip_id, sim_seed)
        st = chip.lattice.state
        d = chip.lattice.global_density()
        print(f"Chip {chip_id} (lattice seed {sim_seed + chip_id})")
        for line in _format_lattice_rows(st, lattice_rows):
            print(f"  {line}")
        print(f"  Density: {d:.4f}\n")


def _vocab_symbols(fold) -> set[str]:
    return set(fold.grounded_symbols.values())


def _vocab_keys(fold) -> set[str]:
    return {repr(k) for k in fold.grounded_symbols}


def main() -> int:
    ap = argparse.ArgumentParser(description="ADN grille + overlap vocabulaire grounded (stub folded).")
    ap.add_argument("--seed-a", type=int, default=42)
    ap.add_argument("--seed-b", type=int, default=7)
    ap.add_argument("--n-chips", type=int, default=8)
    ap.add_argument("--n-events", type=int, default=1200)
    ap.add_argument("--dna-rows", type=int, default=10, help="Lignes de grille affichées par chip.")
    ap.add_argument("--hook", action="store_true", help="Activer KENTA_HOOK_VALIDATION + emergence_validation.yaml")
    args = ap.parse_args()

    if args.hook:
        os.environ["KENTA_HOOK_VALIDATION"] = "1"
        os.environ["EMERGENCE_VALIDATION_ADN"] = str((_HOOK / "emergence_validation.yaml").resolve())
    else:
        os.environ.pop("KENTA_HOOK_VALIDATION", None)
        os.environ.pop("EMERGENCE_VALIDATION_ADN", None)

    fcd = _load_demo()
    _print_dna_banner(fcd, args.seed_a, 3, args.dna_rows)
    _print_dna_banner(fcd, args.seed_b, 3, args.dna_rows)

    run_a = fcd.run_simulation(n_chips=args.n_chips, n_events=args.n_events, seed=args.seed_a)

    fcd = _load_demo()
    if args.hook:
        os.environ["KENTA_HOOK_VALIDATION"] = "1"
        os.environ["EMERGENCE_VALIDATION_ADN"] = str((_HOOK / "emergence_validation.yaml").resolve())
    else:
        os.environ.pop("KENTA_HOOK_VALIDATION", None)
        os.environ.pop("EMERGENCE_VALIDATION_ADN", None)
    run_b = fcd.run_simulation(n_chips=args.n_chips, n_events=args.n_events, seed=args.seed_b)

    va_sym, vb_sym = _vocab_symbols(run_a), _vocab_symbols(run_b)
    va_key, vb_key = _vocab_keys(run_a), _vocab_keys(run_b)

    def _j(a: set[str], b: set[str]) -> tuple[int, int, int, float]:
        inter = a & b
        union = a | b
        j = len(inter) / len(union) if union else 0.0
        return len(inter), len(union), len(a), j

    i_s, u_s, _, j_s = _j(va_sym, vb_sym)
    i_k, u_k, _, j_k = _j(va_key, vb_key)

    print("=== Vocabulaire grounded ===")
    print(f"  seed_a={args.seed_a}  |clés dict|={len(run_a.grounded_symbols)}  |symboles distincts|={len(va_sym)}")
    print(f"  seed_b={args.seed_b}  |clés dict|={len(run_b.grounded_symbols)}  |symboles distincts|={len(vb_sym)}")
    print()
    print("  Métrique A — chaînes sym_* (peu discriminantes dans ce stub) :")
    print(f"    |intersection|={i_s}  |union|={u_s}  Jaccard={j_s:.4f} (~{100.0 * j_s:.1f} %)")
    print()
    print("  Métrique B — clés complètes (repr tuple ; plus fidèle au « kaboom » narratif) :")
    print(f"    |intersection|={i_k}  |union|={u_k}  Jaccard={j_k:.4f} (~{100.0 * j_k:.1f} %)")
    print()
    print(
        "Interprétation (stub) : beaucoup de **clés** groundées, mais peu de **symboles** "
        "textuels distincts (sym_{context}_{size}_{densité×10}) — un « 82 % partagé » sur "
        "les chaînes peut surtout refléter ce pliage, pas une convergence mystique. "
        "Pour comparer des « personnalités » de chips, instrumente plutôt la traçabilité "
        "par chip_id sur les clés (prochaine couche)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
