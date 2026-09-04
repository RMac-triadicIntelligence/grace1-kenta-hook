#!/usr/bin/env python3
"""
Démo « hook KENTA » sur une couche folded — STUB, pas GRACE-1 v4 officiel.

- KENTA_HOOK_VALIDATION=1  → applique emergence_validation.yaml (PyYAML requis).
- Sinon                    → pas de filtre (comparaison A/B simple).

Si la validation refuse : on réinitialise le compteur de cooccurrence pour cette clé
(évite un blocage silencieux sur count >= SEUIL_MOT).
"""
from __future__ import annotations

import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# Stubs lattice (remplacer par grace1_demo quand intégré au corpus Rusty)
# ---------------------------------------------------------------------------


class SDKPTuple:
    __slots__ = ("size", "density", "kinetics", "position")

    def __init__(self, size: int, density: float, kinetics: float, position: tuple[int, int]):
        self.size = size
        self.density = density
        self.kinetics = kinetics
        self.position = position


class DummyLattice:
    def __init__(self, rows: int = 10, cols: int = 10, seed: int = 0):
        self.rows = rows
        self.cols = cols
        rng = np.random.default_rng(seed)
        self.state = rng.integers(0, 2, (rows, cols))

    def global_density(self) -> float:
        return float(np.mean(self.state))

    def global_activity(self) -> float:
        return float(np.std(self.state.astype(float)))

    def fold(self, pos: tuple[int, int], strength: float):
        flipped = [(int(pos[0]), int(pos[1]))]
        velocities = [float(strength)]
        return flipped, velocities


def compute_sdkp(flipped, velocities, shape: tuple[int, int]) -> SDKPTuple:
    _rows, _cols = shape
    return SDKPTuple(
        size=len(flipped),
        density=float(np.mean(velocities)) if velocities else 0.0,
        kinetics=float(np.var(velocities)) if velocities else 0.0,
        position=(int(flipped[0][0]), int(flipped[0][1])),
    )


class ConsciousnessLayer:
    def __init__(self) -> None:
        self.grounded_symbols: dict = {}
        self.coherence = 0.0

    def receive(self, sdkp: SDKPTuple, context: str, _i: int) -> None:
        del sdkp, context, _i

    def decay(self) -> None:
        self.coherence *= 0.999


# ---------------------------------------------------------------------------
# Validation externe (lecture YAML si dispo)
# ---------------------------------------------------------------------------

_ADN_CACHE: dict | None = None


def _load_adn() -> dict:
    global _ADN_CACHE
    if _ADN_CACHE is not None:
        return _ADN_CACHE
    path = os.environ.get("EMERGENCE_VALIDATION_ADN", "").strip()
    if not path:
        p = Path(__file__).resolve().parent / "emergence_validation.yaml"
        path = str(p)
    fp = Path(path)
    if not fp.is_file():
        _ADN_CACHE = {"regles": []}
        return _ADN_CACHE
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(fp.read_text(encoding="utf-8")) or {}
    except Exception:
        _ADN_CACHE = {"regles": []}
        return _ADN_CACHE
    _ADN_CACHE = data if isinstance(data, dict) else {"regles": []}
    return _ADN_CACHE


def kenta_validate(payload: dict) -> dict:
    """
    payload attendu : symbol, context, contributors
    Retour : {"statut": "valide" | "invalide" | "partiel", "regle": str|None}
    """
    if os.environ.get("KENTA_HOOK_VALIDATION", "").strip() not in ("1", "true", "yes"):
        return {"statut": "valide", "regle": None, "bypass": True}

    ctx = str(payload.get("context", ""))
    contributors = int(payload.get("contributors", 0))
    adn = _load_adn()
    regles = adn.get("regles") or []
    if not isinstance(regles, list):
        return {"statut": "partiel", "regle": None}

    matched: list[tuple[str, str]] = []
    for r in regles:
        if not isinstance(r, dict):
            continue
        rid = str(r.get("id", ""))
        cond = r.get("condition") or {}
        if not isinstance(cond, dict):
            continue
        cctx = str(cond.get("context", ""))
        if cctx and cctx != ctx:
            continue
        cmin = cond.get("contributors_min")
        if cmin is not None and contributors < int(cmin):
            continue
        st = str(r.get("statut", "partiel")).lower()
        if st not in ("valide", "invalide", "partiel"):
            st = "partiel"
        matched.append((rid, st))

    for rid, st in matched:
        if st == "invalide":
            return {"statut": "invalide", "regle": rid}
        if st == "valide":
            return {"statut": "valide", "regle": rid}

    return {"statut": "partiel", "regle": None}


# ---------------------------------------------------------------------------
# Cœur démo
# ---------------------------------------------------------------------------


class Chip:
    def __init__(self, chip_id: int, seed: int):
        self.chip_id = chip_id
        self.lattice = DummyLattice(seed=seed + chip_id)
        self.consciousness = ConsciousnessLayer()


class FoldedConsciousness:
    SEUIL_MOT = 5
    SEUIL_MELODIE = 3

    def __init__(self, chips: list[Chip]):
        self.chips = chips
        self.cooccurrence_counts: Counter = Counter()
        self.pair_contributors: defaultdict = defaultdict(set)
        self.grounded_symbols: dict = {}
        self.coherence = 0.0
        self.validation_rejets = 0

    def folded_context(self) -> str:
        md = float(np.mean([c.lattice.global_density() for c in self.chips]))
        ma = float(np.mean([c.lattice.global_activity() for c in self.chips]))
        if 0.35 <= md <= 0.65 and ma < 0.45:
            return "equilibre"
        if ma >= 0.45 and md < 0.5:
            return "anomalie_low"
        if ma >= 0.45 and md >= 0.5:
            return "anomalie_high"
        return "drift"

    def receive(self, sdkp: SDKPTuple | None, context: str, event_index: int, chip_id: int):
        if sdkp is None:
            return None

        key = (sdkp.size, round(sdkp.density, 4), context)
        self.pair_contributors[key].add(chip_id)

        if key in self.grounded_symbols:
            self.coherence = min(12.0, self.coherence + 0.1)
            return self.grounded_symbols[key]

        self.cooccurrence_counts[key] += 1
        count = self.cooccurrence_counts[key]

        if count >= self.SEUIL_MELODIE and count < self.SEUIL_MOT:
            self.coherence = min(12.0, self.coherence + 0.05)

        if count < self.SEUIL_MOT:
            return None

        symbol = f"sym_{context}_{sdkp.size}_{int(sdkp.density * 10)}"
        validation = kenta_validate(
            {
                "symbol": symbol,
                "context": context,
                "contributors": len(self.pair_contributors[key]),
            }
        )
        if validation.get("statut") != "valide":
            self.validation_rejets += 1
            self.cooccurrence_counts[key] = 0
            self.pair_contributors[key].clear()
            return None

        self.grounded_symbols[key] = symbol
        self.coherence = min(12.0, self.coherence + 1.0)
        return symbol

    def decay(self) -> None:
        self.coherence *= 0.999


def choose_feedback(chip: Chip, context: str, rng: np.random.Generator, suppression: float = 0.8):
    density = chip.lattice.global_density()
    state = chip.lattice.state

    if context == "equilibre":
        if rng.random() < suppression:
            return None
        candidates = np.argwhere(state == 0)
        strength = float(rng.uniform(0.1, 0.3))
    elif context == "anomalie_high":
        candidates = np.argwhere(state == 1)
        strength = float(rng.uniform(0.3, 0.6))
    elif context == "anomalie_low":
        candidates = np.argwhere(state == 0)
        strength = float(rng.uniform(0.3, 0.6))
    else:
        candidates = np.argwhere(state == 0)
        strength = float(rng.uniform(0.2, 0.5))

    if len(candidates) == 0:
        pos = (int(rng.integers(0, chip.lattice.rows)), int(rng.integers(0, chip.lattice.cols)))
    else:
        r, c = candidates[rng.integers(0, len(candidates))]
        pos = (int(r), int(c))
    return pos, strength


def run_simulation(n_chips: int = 6, n_events: int = 200, suppression: float = 0.8, seed: int = 42) -> FoldedConsciousness:
    rng = np.random.default_rng(seed)
    chips = [Chip(i, seed) for i in range(n_chips)]
    fold = FoldedConsciousness(chips)

    for i in range(n_chips * n_events):
        context = fold.folded_context()
        chip = chips[int(rng.integers(0, n_chips))]
        action = choose_feedback(chip, context, rng, suppression)
        if action is None:
            fold.decay()
            for c in chips:
                c.consciousness.decay()
            continue
        pos, strength = action
        flipped, velocities = chip.lattice.fold(pos, strength)
        sdkp = compute_sdkp(flipped, velocities, (chip.lattice.rows, chip.lattice.cols))
        fold.receive(sdkp, context, i, chip.chip_id)
        chip.consciousness.receive(sdkp, context, i)

    return fold


def main() -> int:
    hook = os.environ.get("KENTA_HOOK_VALIDATION", "").strip() in ("1", "true", "yes")
    print("=== folded_consciousness_kenta_demo (STUB) ===")
    print(f"KENTA_HOOK_VALIDATION: {hook}")
    f = run_simulation()
    print(f"Grounded keys: {len(f.grounded_symbols)}")
    print(f"Coherence (scalar demo): {f.coherence:.4f}")
    print(f"Validation rejets (reset compteur): {f.validation_rejets}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
