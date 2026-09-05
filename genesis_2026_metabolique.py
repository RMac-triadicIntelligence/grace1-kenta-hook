#!/usr/bin/env python3
"""
Genesis 2026 — boucle **déterministe** « champ swarm → vocabulaire méridien » (ADN Kabuto).

- Lit la traduction via `traduire_swarm()` (aucune écriture disque).
- Option `--physiology` : enchaîne l’adaptation méridiens réelle (écrit `state/`, peut vibrer).
- Option `--vibrer-every N` : dépose des vibrations `communication/` (toile) sans simuler un influx.

Ce n’est **pas** c302 / NEURON ni le stub folded ; c’est la **carte industrielle** rendue exécutable :
un flux numérique déclarable qui nourrit la physiologie KENTA **telle qu’elle existe** dans le dépôt.

Usage (racine KENTA dans PYTHONPATH, ou depuis ce dossier) :

    cd ~/KENTA/examples/grace1_kenta_hook
    export KENTA_ROOT=~/KENTA
    python3 genesis_2026_metabolique.py --cycles 100
    python3 genesis_2026_metabolique.py --cycles 100 --physiology
    python3 genesis_2026_metabolique.py --cycles 100 --vibrer-every 25
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

_HOOK = Path(__file__).resolve().parent
_DEFAULT_KENTA = _HOOK / "vendor" / "kenta-minimal"
# Prefer KENTA_ROOT env; else vendored minimal slice; else Jean's grandparent layout.
_fallback = _DEFAULT_KENTA if _DEFAULT_KENTA.is_dir() else _HOOK.parents[1]
_KENTA_ROOT = Path(os.environ.get("KENTA_ROOT", str(_fallback))).expanduser().resolve()
os.environ["KENTA_ROOT"] = str(_KENTA_ROOT)
sys.path.insert(0, str(_KENTA_ROOT))


def champ_swarm_deterministe(cycle: int) -> dict[str, object]:
    """Champ lisse, borné, reproductible (aucun RNG). Inspiré « quantum-inspired » sans prétention physique."""
    t = float(cycle)
    c_raw = 0.5 + 0.45 * math.sin(t / 20.0)
    c = max(0.0, min(1.0, c_raw))
    s_raw = 0.15 + 0.55 * abs(math.cos(t / 13.7))
    s = max(0.0, min(1.0, s_raw))
    killed = cycle >= 10 and (cycle % 47) == 46
    return {"C": c, "S": s, "killed": killed, "step": cycle, "alive": not killed}


def main() -> int:
    ap = argparse.ArgumentParser(description="Genesis 2026 — métabolisme swarm TQNM → méridien (déterministe).")
    ap.add_argument("--cycles", type=int, default=100, help="Nombre de cycles (défaut 100).")
    ap.add_argument(
        "--physiology",
        action="store_true",
        help="Appelle Kabuto complet (compteur méridiens + possibles vibrations méridien).",
    )
    ap.add_argument(
        "--vibrer-every",
        type=int,
        default=0,
        metavar="N",
        help="Si N>0, émet une vibration Genesis2026 tous les N cycles (toile communication/).",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Fichier JSONL de sortie (défaut: genesis_2026_runs/run_<UTC>.jsonl sous ce dossier).",
    )
    args = ap.parse_args()

    from core.bibliotheques.kabuto_adapter_swarm_tqnm import executer as swarm_physio, traduire_swarm

    out_dir = _HOOK / "genesis_2026_runs"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_path = args.out or (out_dir / f"run_{stamp}.jsonl")

    recent_etats: list[str] = []
    histo = Counter()
    vibrer = None
    if args.vibrer_every > 0:
        from core.toile_collective import vibrer as _vibrer

        vibrer = _vibrer

    print(f"Genesis 2026 — KENTA_ROOT={os.environ.get('KENTA_ROOT')}")
    print(f"Cycles={args.cycles} physiology={args.physiology} vibrer_every={args.vibrer_every}")
    print(f"Transcript → {out_path}\n")

    with open(out_path, "w", encoding="utf-8") as jf:
        for cycle in range(args.cycles):
            meta = champ_swarm_deterministe(cycle)
            etat = traduire_swarm(meta)
            recent_etats.append(etat)
            histo[etat] += 1

            nut = sum(1 for e in recent_etats[-12:] if e in ("tension", "critique", "blocage")) / min(
                12, len(recent_etats)
            )

            row = {
                "genesis": "2026",
                "cycle": cycle,
                "C": round(float(meta["C"]), 6),
                "S": round(float(meta["S"]), 6),
                "killed": bool(meta["killed"]),
                "etat_agrege": etat,
                "inter_facet_pressure_12": round(nut, 4),
            }

            if args.physiology:
                row["physiology"] = swarm_physio(
                    {"C": meta["C"], "S": meta["S"], "killed": meta["killed"], "step": cycle, "alive": meta["alive"]}
                )

            jf.write(json.dumps(row, ensure_ascii=False) + "\n")

            if vibrer is not None and args.vibrer_every > 0 and cycle % args.vibrer_every == 0:
                vibrer(
                    source="Genesis2026",
                    objet="metabolisation_champ_swarm_tqnm",
                    type_signal="information",
                    message=f"cycle={cycle} etat={etat}",
                    metadata={
                        "cycle": cycle,
                        "C": meta["C"],
                        "S": meta["S"],
                        "killed": meta["killed"],
                        "etat_agrege": etat,
                        "inter_facet_pressure_12": nut,
                    },
                )

    print("Histogramme états agrégés (traduction ADN swarm) :")
    for k, v in histo.most_common():
        print(f"  {k}: {v}")
    print(f"\nTerminé — {args.cycles} lignes dans {out_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
