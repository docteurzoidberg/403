# Faisceau électrique de la 403

Fiabilisation et extension du faisceau électrique **Peugeot 403 Break** (projet Crazy Dust 2027).

Repris le 2026-12-14 de Volt, l'agent électricien d'openclaw (projets `harness-403` et `gadgets`), avec ses
notes : `NOTES.md` (faisceau capot et habitacle), `gadgets/NOTES.md` (faisceau des gadgets du toit),
`img/NOTES.md` (bibliothèque d'images).

## Objectif
- Fiabiliser le faisceau existant côté capot et habitacle
- Isoler la batterie par sectionneur
- Protéger les circuits par fusibles MIDI (puissance) et ATO (accessoires)
- Permettre l'ajout facile d'accessoires futurs
- Documenter le câblage de manière rigoureuse et versionnée

## Structure des fichiers
```
electricite/                 — sources (ce dossier)
  capot/capot.yml            — schéma côté capot
  habitacle/habitacle.yml    — schéma côté habitacle
  cables/cables.yml          — référentiel fabrication : câbles + cosses réelles
  gadgets/                   — faisceau des gadgets du toit
    habitacle.yml            — habitacle / baie moteur → connecteur fixe côté voiture
    car_to_roof.yml          — faisceau AMOVIBLE voiture ↔ toit
    toit.yml                 — connecteur fixe côté toit → relais → équipements
  img/                       — bibliothèque commune d'images (composants, cosses)
  generate.sh                — régénère tous les schémas
  requirements.txt           — WireViz 0.4.1 et ses dépendances, figées
  .venv/                     — créé par generate.sh, non versionné
  archive/                   — archive locale du travail de Volt, non versionnée

vehicule/04-preparation-raid/electricite/schemas/
                             — sorties générées : <nom>.png, <nom>.svg, <nom>.bom.tsv
                               (capot, habitacle, cables, gadgets-habitacle,
                               gadgets-car-to-roof, gadgets-toit) — ne pas modifier à la main
```
## Schémas actifs

### capot.yml — Côté capot
**Topologie :**
```
BAT_POS (+12V)
  └─ W_BAT_SECT (35mm² RD) ─→ SECTIONNEUR (IN)
       └─ W_SECT_DEM (35mm² RD) ─→ DEMARREUR (+BAT)
            └─ W_DEM_PF (10mm² RD) ─→ PF_MIDI2 (IN)
                 ├─ F1-OUT ─ W_PF1_HAB (6mm² RD) ──→ PAREFEU [+PERM]
                 └─ F2-OUT ─ W_PF2_RELAI (4mm² OG) ─→ RELAI_APC [30-ALIM]

RELAI_APC
  ├─ 85-COIL+ ←─ W_APC_COIL (0.75mm² GN) ←─ PAREFEU [APC_IN]
  ├─ 86-COIL- ─→ W_COIL_GND (0.75mm² BK) ─→ MASSE_CAPOT [M1]
  └─ 87-OUT ──→ W_RELAI_HAB (4mm² OG) ──→ PAREFEU [APC_OUT]

KLAXON (Ooga)
  ├─ + ←─ W_KLAXON_PWR (4mm² OG) ←─ PAREFEU [KLAXON+]
  └─ - ─→ W_KLAXON_GND (2.5mm² BK) ─→ MASSE_CAPOT [M2]
```

**Composants capot :**
| Composant | Rôle |
|-----------|------|
| SECTIONNEUR | Sectionneur 12V/100A — isole batterie |
| PF_MIDI2 | Porte-fusible MIDI 2×30A — protection puissance |
| RELAI_APC | Relai 30A — commute +APC puissance (commandé depuis habitacle) |
| MASSE_CAPOT | Barrette masse 4 points — masse commune capot |
| KLAXON | Klaxon Ooga 12V |
| PAREFEU | Connecteur cloison 4 broches (+PERM, APC_IN, APC_OUT, KLAXON+) |

---

### habitacle.yml — Côté habitacle
**Topologie :**
```
PAREFEU [+PERM] ─→ W_PERM (6mm² RD) ─→ DISTRIB_ORIG (+PERM véhicule)
PAREFEU [APC_IN] ←─ W_APC_IN (0.75mm² GN) ←─ APC_ORIG (+APC contact 403)
PAREFEU [APC_OUT] ─→ W_APC_OUT (4mm² OG) ─→ PF_ATO4 (IN)
PAREFEU [KLAXON+] ←─ W_RELAI_KLAXON (4mm² OG) ←─ RELAI_KLAXON [87-OUT]

PF_ATO4 (+APC puissance commuté par relai APC capot)
  ├─ F1-OUT (5A) ─→ W_PF1_SWITCH (0.75mm² BU) ─→ INTERRUPTEUR (IN)
  │               INTERRUPTEUR (OUT) ─→ W_SWITCH_COIL (0.75mm² BU) ─→ RELAI_KLAXON [85-COIL+]
  ├─ F2-OUT (15A) ─→ W_PF2_RELAI (4mm² OG) ─→ RELAI_KLAXON [30-ALIM]
  ├─ F3-OUT (10A) ─→ W_USB_BLOC (1.5mm² RD) ─→ PLATINE_USB (IN)
  └─ F4-OUT — libre

RELAI_KLAXON
  ├─ 86-COIL- ─→ W_COIL_GND (0.75mm² BK) ─→ MASSE_HAB [M1]
  └─ 87-OUT ──→ W_RELAI_KLAXON (2.5mm² OG) ──→ PAREFEU [KLAXON+] ──→ capot

PLATINE_USB
  └─ GND ─→ W_USB_GND (0.75mm² BK) ─→ MASSE_HAB [M2]
```

**Composants habitacle :**
| Composant | Rôle |
|-----------|------|
| PF_ATO4 | Porte-fusible ATO 4 voies — +APC puissance (F1: 5A switch, F2: 15A relai, F3: 10A platine USB, F4 libre) |
| INTERRUPTEUR | Switch klaxon tableau de bord — connexions ferrules 0.75mm² |
| RELAI_KLAXON | Relai 30A — commande klaxon Ooga |
| PLATINE_USB | Platine USB / allume-cigare 108W (9A) — sur F3 |
| MASSE_HAB | Barrette masse 2 points — masse commune habitacle |
| DISTRIB_ORIG | Distribution +PERM vers faisceau origine véhicule |
| APC_ORIG | +APC d'origine 403 (contact) — commande relai APC capot |
| PAREFEU | Connecteur cloison 4 broches (+PERM, APC_IN, APC_OUT, KLAXON+) |

---

## Connecteur PAREFEU — règle de synchronisation
⚠️ Le connecteur `PAREFEU` est **identique dans les deux schémas** (4 broches : +PERM, APC_IN, APC_OUT, KLAXON+).
Toute modification doit être répercutée **simultanément** dans `capot.yml` ET `habitacle.yml`.
- Position dans capot.yml : **dernier** connecteur / derniers câbles
- Position dans habitacle.yml : **premier** connecteur / premiers câbles

## Mise en forme schémas
- Connecteurs : `bgcolor_title: "#cce5ff"` (bleu clair sur titre)
- PAREFEU : `bgcolor: "#ffe0b2"` (fond orange complet — identique des deux côtés)
- Position PAREFEU : **toujours à DROITE dans capot.yml, toujours à GAUCHE dans habitacle.yml**
- Notes multilignes : méthode bloc YAML `|`, couper aux séparateurs `—` et points
  (les `\n` en string et les listes YAML ne rendent pas correctement)

## Conventions cosses
- **Code couleur par section** : 0.5–<1.5mm² → ROUGE / 1.5mm² → BLEU / 1.5–2.5mm² → BLEU / 4–6mm² → JAUNE
- Même diamètre + sections différentes = couleurs différentes
- **Interrupteur klaxon** : ferrules 0.75mm² (pas de cosses œil sur ce composant)
- Cosses à sertir, type selon équipement en bout de câble
- Diamètre barrettes de masse (M6 supposé) : ⚠️ à confirmer terrain

## Génération WireViz
Prérequis système : Graphviz (`dot`), `sudo apt install graphviz`. Le script crée son `.venv/` au premier lancement.

```bash
electricite/generate.sh                      # tous les schémas
electricite/generate.sh capot habitacle      # seulement ceux-là (noms de sortie)
```
Toujours régénérer après une modification d'un YAML, et commiter le YAML avec ses sorties.

## Statut
🟡 En cours — schémas capot, habitacle et cables (référentiel fab) fonctionnels (0 warning WireViz)
- Annotations cosses et notes multilignes validées
- Reste : mesures terrain (longueurs, diamètres barrettes masse, sections câbles origine)

## À confirmer sur véhicule
- Section exacte câble démarreur → habitacle (supposé 6mm²)
- Emplacement shunt ampèremètre (intégré dynamo ou côté habitacle ?)
- Présence et emplacement boîte fusibles origine
- Circuit de masse existant (emplacement, section)
