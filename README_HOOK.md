# Démonstration « hook validation » — fork expérimental (hors papier GRACE-1 v4)

**Ce dossier n’est pas** le simulateur officiel du draft McMurray (lattices 4×4, SDKP, 900 événements).  
C’est un **bac à sable minimal** pour montrer à Rusty **où** une validation externe style KENTA peut se brancher **sans** mélanger la logique dans le cœur du simulateur.

**Prérequis Python** : `numpy` (et `pyyaml` pour les règles). Depuis la racine KENTA : `source .venv/bin/activate` puis dépendances déjà listées dans `install/requirements.txt` (`bash install.sh` ou `pip install -r install/requirements.txt`).

## Fichiers

| Fichier | Rôle |
|---------|------|
| `folded_consciousness_kenta_demo.py` | Grilles factices + `FoldedConsciousness.receive` + hook **optionnel** |
| `emergence_validation.yaml` | Règles déclaratives **dures** (anomalie_high → invalide = quasi plus d’ancrage) |
| `emergence_validation_relaxed.yaml` | Même schéma, **anomalie_high** autorisée (`valide`) pour comparer |
| `creative_pressure_v3.yaml` | Jeu de règles alternatif (sweeps Rusty / « creative v3 ») |
| `kenta_dna_vocab_report.py` | ADN grilles + Jaccard clés vs symboles (deux lectures du « vocab partagé ») |
| `genesis_2026_metabolique.py` | **Genesis 2026** : 100 cycles (ou N) swarm déterministe → méridien Kabuto + transcript JSONL ; options `--physiology`, `--vibrer-every` |
| `GENESIS_2026_CARTE.md` | Carte narrative Rusty ↔ ce qui est vrai / faux / à brancher dans le dépôt |

## Lancer

```bash
cd examples/grace1_kenta_hook
python3 folded_consciousness_kenta_demo.py
```

Sans variable d’environnement : hook **désactivé** (comportement proche « Rusty seul »).

Avec validation :

```bash
export KENTA_HOOK_VALIDATION=1
export EMERGENCE_VALIDATION_ADN="$(pwd)/emergence_validation.yaml"
python3 folded_consciousness_kenta_demo.py
```

Sweeps automatiques (baseline vs `creative_pressure_v3.yaml`, 8×1200×5 seeds) :

```bash
python3 kenta_experiment_runner.py
```

Rapport **ADN grilles + chevauchement Jaccard** des symboles groundés entre deux seeds (chiffres reproductibles, sans « 82 % » au doigt mouillé) :

```bash
python3 kenta_dna_vocab_report.py
python3 kenta_dna_vocab_report.py --seed-a 42 --seed-b 7 --n-events 1200
```

**Genesis 2026** (champ swarm **déterministe** → traduction ADN Kabuto ; transcript JSONL ; option physiologie réelle ou vibrations Toile) :

```bash
export KENTA_ROOT=~/KENTA
python3 genesis_2026_metabolique.py --cycles 100
python3 genesis_2026_metabolique.py --cycles 100 --physiology
python3 genesis_2026_metabolique.py --cycles 100 --vibrer-every 25
```

Carte narrative / industrie / limites : `GENESIS_2026_CARTE.md`.

**Hook validation (dial)** : le YAML par défaut `emergence_validation.yaml` met `anomalie_high` en **`invalide`** → presque plus d’ancrages (le stub concentre les répétitions là). Variante plus permissive : `emergence_validation_relaxed.yaml`. Seul le statut **`valide`** ancre un symbole ; **`partiel`** refuse encore (voir commentaire en tête de `emergence_validation.yaml`).

## Honnêteté scientifique (à dire à Rusty)

- Le **cliff** du papier vient des **règles d’autorisation** (suppression `p`) + seuil de cooccurrence.  
- Une **validation externe** qui refuse certains groundings **change** la dynamique : c’est une **hypothèse nouvelle**, pas une « correction » du modèle publié.  
- Pour comparer au Table 1 / figures, il faut **son** code (`grace1_v4_full.py`), pas ce stub.

## Lien avec KENTA « vrai »

- Pont historique Kuramoto : `tools/GRACE1Simulator_kenta_bridge.py` (ancien arbre disque).  
- Pont actuel : `core/bibliotheques/grace1_toile_bridge.py` + `adn/grace1.yaml` (autre sémantique que SDKP v4).

Une intégration propre v4 ↔ Toile demanderait un **contrat d’influx** dédié (faits seuls), pas ce démo seul.
