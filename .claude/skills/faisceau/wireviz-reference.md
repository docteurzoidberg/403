# WireViz 0.4.1 — référence

Reprise de la référence de Volt (agent électricien d'openclaw), le 2026-12-14. Source : dépôt GitHub
wireviz/wireviz, version 0.4.1 (2024-07-13).

---

## Prérequis
- Python 3.7+
- Graphviz installé (`dot` dans le PATH)
- Installation : `electricite/generate.sh` crée `electricite/.venv/` depuis `electricite/requirements.txt`

## Commande de base
```bash
electricite/.venv/bin/wireviz -f pst -o <dossier> -O <nom> fichier.yml
# -f : g (GV), h (HTML), p (PNG), s (SVG), t (TSV) ; dans ce dépôt, passer par electricite/generate.sh
```

## Structure d'un fichier YAML

```yaml
connectors:    # connecteurs
cables:        # câbles et faisceaux
connections:   # connexions entre composants
additional_bom_items:  # articles BOM supplémentaires
metadata:      # infos harness (titre, description, notes...)
options:       # options globales (couleurs, fonte, mode BOM...)
tweak:         # tweaks GraphViz expérimentaux
```

---

## Connecteurs — attributs

```yaml
X1:
  type: <str>
  subtype: <str>         # ex: female, male
  color: <color>
  notes: <str>           # multilignes supportées
  pincount: <int>        # déduit de pins/pinlabels si omis
  pins: [1, 2, ...]      # numéros de broches (défaut: 1,2,...,n)
  pinlabels: [GND, VCC, RX, TX]
  pincolors: [RD, BK, ...] # couleurs visuelles des broches
  style: simple          # pour ferrules/crimpages monobroches
  show_name: <bool>
  show_pincount: <bool>
  hide_disconnected_pins: <bool>  # défaut: false
  loops: [[1,3], [2,4]]  # court-circuiter 2 broches
  bgcolor: <color>
  bgcolor_title: <color>
  image: ...             # voir section Images
  ignore_in_bom: <bool>
  pn: <str>              # part number interne
  manufacturer: <str>
  mpn: <str>             # manufacturer part number
  supplier: <str>
  spn: <str>             # supplier part number
  additional_components:
    - type: <str>
      subtype: <str>
      qty: <int/float>
      qty_multiplier: pincount | populated | unpopulated
      ...
```

---

## Câbles — attributs

```yaml
W1:
  category: bundle       # faisceau (rendu en pointillés, BOM par fil)
  type: <str>
  gauge: 0.25 mm2        # ou: 24 AWG, ou simple nombre (assumé mm²)
  show_equiv: true       # affiche conversion mm²↔AWG
  length: 1.5            # en mètres par défaut
  # length: 2.5 ft       # unité personnalisée possible
  shield: true           # ou une couleur (ex: SN)
                         # accessible via 's' dans connections
  wirecount: <int>
  colors: [RD, BK, GN]  # liste couleurs (répétée si < wirecount)
  color_code: DIN        # ou IEC, TEL, TELALT, T568A, T568B, BW
  wirelabels: [+12V, GND, CAN-H]
  color: <color>         # couleur de gaine
  notes: <str>
  bgcolor: <color>
  bgcolor_title: <color>
  show_name: <bool>
  show_wirecount: <bool>
  show_wirenumbers: <bool>
  ignore_in_bom: <bool>
  pn / manufacturer / mpn / supplier / spn
  additional_components: ...
  image: ...
```

---

## Connexions

Règle fondamentale : alterner connecteurs et câbles.

```yaml
connections:
  - # connexion simple
    - X1: 1            # broche par numéro
    - W1: 1            # fil par numéro
    - X2: GND          # broche par label (si unique)

  - # connexions parallèles
    - X1: [1-4]        # plage auto-étendue
    - W1: [1,2,3,4]    # liste explicite
    - X2: [1,2,4,3]    # croisement possible

  - # bouclier
    - X1: 1
    - W1: s            # 's' = shield

  - # ferrule auto-générée
    - F.               # un nouveau par connexion parallèle
    - W1: [1-4]
    - X1: [1-4]

  - # flèches entre broches (raccord de connecteurs)
    - X1: [1-4]
    - [-->, -->, -->, -->]   # ou <--, <-->, --
    - X2: [1-4]

  - # flèche entre connecteurs (accouplement)
    - X1
    - ==>              # ou <==, <==>, ==
    - X2

  - # composant isolé (pour l'afficher quand même)
    - X1
```

**Référence des fils :** par numéro, par label (`wirelabels`), ou par couleur si non ambiguë.

---

## Autogeneration

Syntaxe : `Template.NouvelleInstance`

```yaml
connectors:
  F:            # template ferrule
    style: simple

connections:
  -
    - F.        # génère une instance anonyme par connexion
    - W1: [1-4]
    - X1: [1-4]
  -
    - [F.F1, F.F2, F.F3]  # instances nommées, réutilisables
    - C.C1: [1-3]
    - X.X1: [1-3]
  -
    - [F1, F2, F3]         # réutilisation des instances nommées
    - C.C2: [1-3]
    - X.X2: [1-3]
```

Le séparateur par défaut est `.` — configurable via `options.template_separator`.

---

## Codes couleurs câbles

| Code | Norme |
|------|-------|
| `DIN` | DIN 47100 : WH/BN/GN/YE/GY/PK/BU/RD/BK/VT/... |
| `IEC` | IEC 60757 : BN/RD/OG/YE/GN/BU/VT/GY/WH/BK/... |
| `TEL` | 25-pair color code |
| `TELALT` | 25-pair alternatif |
| `T568A` | TIA/EIA-568A (Ethernet) |
| `T568B` | TIA/EIA-568B |
| `BW` | Alternance noir/blanc |

---

## Couleurs disponibles

| Code | Couleur | Code | Couleur |
|------|---------|------|---------|
| BK | Noir | WH | Blanc |
| GY | Gris | PK | Rose |
| RD | Rouge | OG | Orange |
| YE | Jaune | OL | Vert olive |
| GN | Vert | TQ | Turquoise |
| LB | Bleu clair | BU | Bleu |
| VT | Violet | BN | Marron |
| BG | Beige | IV | Ivoire |
| SL | Slate | CU | Cuivre |
| SN | Étain | SR | Argent |
| GD | Or | | |

Fil bicolore : concaténer, ex. `GNYE` (vert-jaune).
Hex : `"#FF0000"` ou `"#FF0000:#00FF00"` (guillemets obligatoires).

---

## BOM — Bill of Materials

Généré automatiquement pour tous les connecteurs, câbles et fils (sauf `ignore_in_bom: true`).

Articles supplémentaires dans un composant :
```yaml
additional_components:
  - type: Crimp
    subtype: KK 254, 22-30 AWG
    qty_multiplier: populated   # ou: wirecount, terminations, length, total_length
    manufacturer: Molex
    mpn: 08500030
```

Articles BOM indépendants (hors graphe) :
```yaml
additional_bom_items:
  - description: Étiquette repérage
    qty: 2
    designators: [X1, X2]
    pn: LABEL-01
```

---

## Options globales

```yaml
options:
  bgcolor: WH              # fond global
  bgcolor_node: WH         # fond des nœuds
  bgcolor_connector: WH
  bgcolor_cable: WH
  bgcolor_bundle: WH
  color_mode: SHORT        # SHORT/FULL/HEX/GER (upper/lower)
  fontname: arial
  mini_bom_mode: true      # résumé BOM dans le nœud (défaut: true)
  template_separator: "."  # séparateur autogeneration
```

---

## Métadonnées

```yaml
metadata:
  title: Faisceau accessoires 403
  description: Circuit alimentation tableau de bord
  notes: Version 1 — brouillon
  # toute clé acceptée, injectée dans le template HTML
```

---

## Images dans les nœuds

```yaml
image:
  src: resources/photo.png
  caption: Vue connecteur
  width: 200       # points
  height: 100
  bgcolor: WH
  scale: true      # false / true / width / height / both
  fixedsize: false
```

---

## Héritage YAML (anchors)

```yaml
connectors:
  X_TEMPLATE: &tmpl
    type: Molex KK 254
    subtype: female
    pinlabels: [GND, VCC, SCL, SDA]
  X1:
    <<: *tmpl
  X2:
    <<: *tmpl
    subtype: male   # override
```

Section `templates:` aussi supportée (liste d'anchors sans render).

---

## Tweak GraphViz (expérimental)

```yaml
tweak:
  override:
    W1:
      color: red
      style: dashed
  append: "// commentaire gv"
```

---

## Limitations connues

- WireViz documente la **construction** de faisceaux individuels — pas le câblage complet d'un véhicule
- Composant défini mais non référencé dans `connections` → warning console (non rendu)
- Images dans sous-dossiers différents : attention aux chemins relatifs avec `-o`

---

## Exemples auto patterns utiles pour faisceau auto

**Faisceau avec ferrules :**
```yaml
connections:
  -
    - F.             # ferrule côté source
    - W1: [1-4]
    - X1: [1-4]
```

**Câble blindé avec masse :**
```yaml
  -
    - X_MASSE: 1
    - W1: s          # shield relié à la masse
```

**Croisement de fils :**
```yaml
  -
    - X1: [1,2,3,4]
    - W1: [1,2,3,4]
    - X2: [3,4,1,2]  # inversion
```
