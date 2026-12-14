# Bibliothèque d'images des schémas

Réunit, le 2026-12-14, la bibliothèque commune de Volt (`projets/img/`), les images du projet gadgets et celles du
faisceau capot et habitacle. `cosse.png`, `smartshunt.png`, `wago3pin.png` et `wago5pin.png` viennent des
pictogrammes de l'utilisateur (aucun schéma ne s'en sert encore).

## Bibliothèque commune (Volt)


Images réutilisables sur tous les projets.
Référencées dans les YAML WireViz via `image: src: ../../img/<fichier>`

## Disponibles

| Fichier | Description |
|---------|-------------|
| `bat.png` | Batterie véhicule 12V (plomb, générique) |
| `aux.png` | Batterie auxiliaire LiFePO4 générique (ex: Power Queen 12.8V 100Ah) |
| `batswitch.png` | Coupe-circuit batterie générique |
| `busbar_red.png` | Busbar 4 voies M8 rouge (+) |
| `busbar_black.png` | Busbar 4 voies M8 noir (-) |
| `relay.png` | Relais générique 12V 20A (5 broches) |
| `megafuse.png` | Porte-fusible Mega générique |
| `fuses.png` | Porte-fusible générique 6 voies |
| `switch.png` | Interrupteur générique |

## À ajouter

- `connector_deutsch_dt.png` — Deutsch DT multi-voies
- `cosse_m8.png` — Cosse œillet M8
- `ferrule.png` — Embout de câblage
- `splice.png` — Point de dérivation

## Usage WireViz

```yaml
connectors:
  MON_CONNECTEUR:
    image:
      src: ../../img/relay.png
      caption: Relais 12V 20A
```

## Images du projet gadgets (Volt)


Images spécifiques au sous-projet faisceau toit Peugeot 403.
Référencées dans les YAML WireViz via `image: src: img/<fichier>`

## Disponibles

| Fichier | Description |
|---------|-------------|
| `orion.png` | Victron Orion-Tr Smart 12/12-18A (DC/DC isolé 18A) |
| `ledbar.png` | Barre LED toit |
| `siren.png` | Sirène toit (sans microphone — micro dans habitacle) |
| `sirenemic.png` | Microphone PTT sirène — côté habitacle |
| `hornspeaker.png` | Haut-parleur type horn (toit) |
| `compressor.png` | Compresseur 12V (toit) |
| `trumpets.png` | Trompettes doubles — 1 seule valve/solénoïde de contrôle |
| `amp.png` | Amplificateur audio Bluetooth 12V (habitacle) |
| `switchpanel.png` | Panneau 5 switches + allume-cigare + voltmètre + USB — **non utilisé dans les schémas pour l'instant** (switches individuels utilisés) |

## À ajouter

| Fichier | Description |
|---------|-------------|

| `busbar_plus.png` | Busbar AUX+ toit |
| `busbar_minus.png` | Busbar AUX- toit |
| `fuse_block.png` | Bloc distribution 4 voies fusionné |

## Note
Pour les éléments génériques (relais, cosses, coupe-circuit, batterie, megafuse),
utiliser la bibliothèque globale : ce même dossier `img/`

## Usage WireViz

```yaml
connectors:
  ORION:
    image:
      src: img/orion.png
      caption: Victron Orion-Tr Smart 12/12-18A
```
