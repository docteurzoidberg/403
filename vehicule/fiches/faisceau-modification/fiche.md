# Modification faisceau électrique

Fiabilisation du câblage d'origine + préparation pour futurs accessoires (hors gadgets raid).

## Matériel

- [x] Coupe-circuit rotatif à clé Master Switch — ref. Amazon B0C36X7LBV (2 clés fournies)
  ![Coupe-circuit à clé](photos/coupe-circuit-cle.png)
- [ ] Support coupe-circuit à concevoir/fabriquer (baie moteur)
- [ ] Tirette + câble bowden (commande habitacle → coupe-circuit)
- [x] Porte-fusible ANL 2 voies bolt-down, couvercle rouge — ref. Amazon B0FLT2RJMW
  ![Porte-fusible ANL 2 voies](photos/porte-fusible-anl.png)
- [x] 2 × fusible ANL 30 A
- [ ] Porte-fusibles ATO 6 voies (habitacle, tiroir de la console haute ; remplace le 4 voies prévu au départ)
- [x] Fusibles ATO : 1 × 20 ou 25 A / 1 × 5 A / réserves
- [ ] Relais 12 V (type 5 broches, 30/40 A) — klaxon Ooga
- [x] Klaxon Ooga (puissance max 18 A)
- [x] Interrupteur momentané (trigger klaxon)
- [ ] Câble automobile multibrin (sections adaptées aux circuits)
- [ ] Cosses à sertir (anneau, fourche — assorties aux sections)
- [ ] Gaine thermorétractable (assortiment diamètres)
- [ ] Gaine tressée ou spiralée
- [ ] Passe-fils caoutchouc (traversées de tôle)

## Schéma d'origine

```
Batterie (+)
    └─ Démarreur (borne +)
           └─ Câble habitacle (tous circuits d'origine)
```

## Schéma modifié

```
Batterie (+)
    └─ Coupe-circuit à clé (baie moteur, proche batterie)
    │      [actionnable depuis habitacle via tirette + câble bowden]
           └─ Démarreur (borne +)
                  └─ Porte-fusible ANL 2 voies (baie moteur)
                         ├─ Voie 1 — 30 A → câble existant habitacle (circuits d'origine)
                         └─ Voie 2 — 30 A → câble vers habitacle
                                            └─ Porte-fusibles ATO 6 voies (tiroir de la console haute)
                                                   ├─ Voie 1 — 20/25 A → Relais klaxon Ooga
                                                   │                          └─ Klaxon Ooga
                                                   ├─ Voie 2 — 5 A    → Interrupteur momentané (trigger relais)
                                                   ├─ Voie 3 — 20 A    → Platine USB (préparation export)
                                                   │                          [chargeur USB-C 40W + prise allume-cigare 150W max]
                                                   └─ Voie 4 — réserve
```

Schémas de câblage détaillés (WireViz) : [capot](../../04-preparation-raid/electricite/capot.md), [habitacle](../../04-preparation-raid/electricite/habitacle.md) et [référentiel des câbles](../../04-preparation-raid/electricite/cables.md).

## À faire

### Baie moteur

#### Phase 1 — Choix et mesures (avant toute commande ou fabrication)

- [x] **Valider le diamètre des boulons du porte-fusible ANL** (entrée et sortie) — **M5** ✅ → besoin de 3 cosses M5 : entrée (démarreur → ANL) + sortie voie 1 (ANL → câble habitacle d'origine) + sortie voie 2 (ANL → nouveau câble accessoire → tiroir électrique)
- [ ] **Définir l'emplacement exact du coupe-circuit** dans la baie moteur (près de la batterie, accessible) — détermine la longueur du câble entre la borne + batterie et le coupe-circuit
- [ ] **Définir la taille des inserts filetés** pour la fixation du support coupe-circuit dans la baie moteur
- [ ] **Définir l'emplacement exact du porte-fusible ANL 2 voies** (côté baie moteur, près du pare-feu)
- [ ] **Confirmer le diamètre du boulon démarreur** (M10 présumé — mesurer sur le véhicule)
- [ ] **Inspecter le câble habitacle existant** (démarreur → habitacle) — relever section, type de cosse, longueur disponible ; vérifier compatibilité avec la sortie du porte-fusible ANL retenu
- [ ] **Calculer la section du câble démarreur → porte-fusible** — selon distance mesurée et courant max du circuit

#### Phase 2 — Fabrication

- [ ] **Fabriquer le support coupe-circuit** → voir [fiche coupe-circuit](../coupe-circuit/fiche.md)
  - [ ] Trouver la tôle (acier 1,6 ou 2 mm, dimensions suffisantes pour le développé)
  - [ ] Découper selon le patron développé
  - [ ] Plier aux lignes de pliage
  - [ ] Souder les pliages
  - [ ] Poser les inserts filetés (taille définie en Phase 1)

#### Phase 3 — Installation

- [ ] **Fixer le support** dans la baie moteur (trouver la visserie adaptée aux inserts choisis)
- [ ] **Monter le coupe-circuit** sur le support
- [ ] **Modifier le câble + batterie (35 mm²)** — séparer en deux segments, longueur segment 1 déterminée à l'étape de validation emplacement :
  - Segment 1 : conserve la cosse batterie → va jusqu'au coupe-circuit → ajouter cosse 35 mm² trou M10 côté coupe-circuit
  - Segment 2 : repart du coupe-circuit → va jusqu'au démarreur → ajouter cosse 35 mm² trou M10 côté coupe-circuit
- [ ] **Installer le porte-fusible ANL 2 voies** à l'emplacement défini en Phase 1
- [ ] **Refaire le câble démarreur → entrée porte-fusible ANL** — section déterminée en Phase 1 ; cosses : M10 côté démarreur / **M5** côté ANL
- [ ] **Déplacer le câble habitacle d'origine** — décrocher du démarreur, remplacer la cosse par une **M5**, brancher sur voie 1 du porte-fusible ANL
- [ ] **Tirer le nouveau câble accessoire** — porte-fusible ANL voie 2 (**M5**) → entrée du porte-fusibles ATO 6 voies du tiroir électrique (taille de borne à relever à réception) ; section à déterminer selon longueur et courant

### Habitacle

→ Détail complet dans les fiches [console haute](../console-haute/fiche.md) et [tiroir électrique](../tiroir-electrique/fiche.md)

#### Phase 1 — Conception et emplacement

- [x] **Concevoir le tiroir électrique** — tiroir imprimé de la console haute : porte-fusibles ATO 6 voies et 4 relais sur une platine d'équipement amovible, façade de commandes amovible (poussoir klaxon + 3 interrupteurs, vis M3), platine allume-cigare + USB-C sous le tiroir
- [x] **Concevoir le support du tiroir** — c'est la console haute : glissières imprimées, console vissée sous une tôle qui reprend les fixations du véhicule
- [x] **Définir l'emplacement** — sous le tableau de bord, au centre, au-dessus de la console centrale (voir la fiche [Consoles](../consoles/fiche.md))
- [ ] **Guidage du faisceau du tiroir** — chaîne porte-câbles HAAMNING7 10 × 30 (commandée) ; support de son embout sur la platine d'équipement à prévoir à réception

#### Phase 2 — Fabrication

- [x] **Imprimer la console haute et le tiroir** — 12 pièces, terminé le 2026-10-21
- [ ] **Réimprimer la façade de commandes** en version M3 ; percer les 4 passages Ø 3,5 du tiroir déjà imprimé
- [ ] **Assembler la console haute** (inserts, flancs, dessous, platine de prises) — en cours au 2026-10-21
- [ ] **Préparer la tôle de la console haute** — 6 écrous à sertir M6, 4 trous Ø 4,5 du logo

#### Phase 3 — Installation et câblage

- [ ] **Fixer la tôle de la console haute** (pare-feu + tableau de bord)
- [ ] **Monter la console haute** sur sa tôle (6 vis CHC M6 × 14)
- [ ] **Câbler le tiroir électrique** (relais, porte-fusibles, boutons, raccordement du câble depuis la baie moteur par la chaîne porte-câbles)

---

## Interventions réalisées

| Date | Intervention | Résultat |
|---|---|---|
| | | |

## Photos

<!-- Ajouter dans photos/ au fil des travaux -->
