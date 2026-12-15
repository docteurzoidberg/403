# Console haute

Console fixée sous le tableau de bord, au centre, au-dessus de la [console centrale](../console-centrale/fiche.md).
Elle regroupe l'électricité accessoire de l'habitacle :

- un **tiroir** qui porte le porte-fusibles accessoires (6 voies) et 4 relais, et qui sort entièrement pour l'accès au
  câblage ;
- la **façade de commandes** du tiroir : poussoir du klaxon et 3 interrupteurs à capot ;
- sous le tiroir, une **platine de prises** : allume-cigare et USB-C ;
- sur la bride côté pare-feu, un **logo décoratif** « CRAZY 403 ».

La console haute n'est pas garnie. Les deux consoles ensemble : [fiche Consoles](../consoles/fiche.md).

![Console haute sous le tableau de bord](photos/rendu-ensemble.png)
*Console haute sous le tableau de bord, vue depuis le siège (console-haute-parametric v112)*

![Console haute vue de dessous](photos/rendu-dessous.png)
*Console haute vue de dessous, comme depuis le siège sous le tableau de bord (console-haute-parametric v112)*

---

## Dimensions

![Dimensions de la console haute](photos/plan-dimensions.png)
*Dimensions de la console haute (console-haute-parametric v112)*

| Élément | Valeur |
|---|---|
| Encombrement hors tout, tôle comprise (largeur × profondeur × hauteur) | 280 × 387,3 × 200,8 mm |
| Console imprimée (largeur × profondeur × hauteur) | 276 × 247 × 116 mm |
| Tiroir (largeur × longueur) | 232,2 × 245 mm |
| Façade de commandes (largeur) | 181,6 mm |
| Platine de prises (hauteur) | 47,1 mm |

---

## Matière et impression

- **Console et tiroir :** PETG noir, imprimés sur Snapmaker U1. La console est faite d'un centre et de deux flancs
  assemblés par vis. Le dessous du centre est en trois plaques imprimées à plat : fond et pente collés à l'époxy,
  cache-câble vissé.
- **Logo :** PETG noir et orange.
- **Impression complète :** 12 pièces, 1 018 g de filament, 1 j 4 h 54.
- **État au 2026-10-21 :** impression terminée, assemblage en cours. La façade de commandes est à réimprimer en
  version M3.

Visserie (détail dans la [fiche Consoles](../consoles/fiche.md)) :
- **Pièces imprimées :** vis à tête fraisée M3 dans 34 inserts à chaud M3 ;
- **Fixation à la tôle :** 6 vis CHC M6 × 14 avec rondelles, dans 6 écrous à sertir M6 ;
- **Logo :** 4 vis BHC M4 × 12 vissées directement dans le PETG.

---

## Fixation

- **Tôle de fixation :** la console est vissée sous une tôle à motif « grain de riz », qui reprend les fixations
  imposées du véhicule. Côté pare-feu, la tôle se fixe par 4 goujons. Sa fixation au tableau de bord reste à faire.
- **Console sur la tôle :** 6 vis CHC M6 × 14 avec rondelles, passées par le dessous des oreilles de la console,
  dans 6 écrous à sertir M6 posés par le dessous de la tôle.
- **Démontage :** la console se démonte sans démonter la tôle. Les vis sont accessibles tiroir sorti.

---

## Tiroir

![Tiroir sorti](photos/rendu-tiroir-sorti.png)
*Tiroir sorti : fusibles et relais accessibles (console-haute-parametric v112)*

- **Coulissement :** sur des glissières imprimées dans la console. Le tiroir sort entièrement (course de 250 mm), ce
  qui donne accès aux fusibles et au câblage.
- **Tiroir fermé :** un cran le retient (lame souple dans la console, bosse sur le tiroir, validés par une éprouvette).
- **Contenu :** porte-fusibles accessoires à lames ATO, 6 voies, et 4 relais 12 V. Ils sont montés sur une platine
  d'équipement amovible au fond du tiroir.

Détail complet : [fiche Tiroir électrique](../tiroir-electrique/fiche.md).

---

## Façade de commandes et prises

![Façade du tiroir et platine de prises](photos/rendu-detail-facade.png)
*Façade du tiroir (klaxon et 3 interrupteurs) et platine USB / allume-cigare (console-haute-parametric v112)*

- **Façade de commandes :** à l'avant du tiroir. Elle porte le poussoir du klaxon (alu anodisé rouge) et 3
  interrupteurs à capot orange. Elle est amovible (4 vis FHC M3 × 8) : on change de façade pour changer les boutons.
- **Platine de prises :** sous le tiroir. Elle porte une prise allume-cigare et des prises USB-C. Elle est vissée par 4
  vis FHC M3 × 8 dans le logement de la console, en retrait d'environ 15 mm sous l'avant du tiroir. Les cotes de ce
  logement reprennent celles d'un support déjà essayé sur la prise réelle.

---

## Logo

- **Emplacement :** sur la face habitacle de la bride côté pare-feu de la tôle.
- **Pièce :** décorative, 123,6 × 144,8 mm, en PETG bicolore. Anneau et crâne en noir ; flammes, étoiles et texte
  « CRAZY 403 » en orange.
- **Fixation :** 4 vis BHC M4 × 12 passées par l'arrière de la bride et vissées directement dans le PETG. La tôle est
  à percer de 4 trous Ø 4,5.

---

## Vue éclatée

![Vue éclatée de la console haute](photos/rendu-eclate.png)
*Vue éclatée de la console haute (console-haute-parametric v112)*

---

## Lien avec le faisceau

- **Arrivée du faisceau :** le faisceau accessoire arrive par le pare-feu. Il est assez long pour suivre la course
  du tiroir, sans connecteur débrochable.
- **Guidage :** une chaîne porte-câbles guide les câbles, par-dessus la tôle, jusqu'à l'arrière du tiroir. C'est une
  HAAMNING7 de 10 × 30 mm intérieur, rayon 28 mm, commandée.
- **Fils :** H07V-K, 2 × 6 mm² et 3 × 4 mm².
- **Alimentation :** le porte-fusibles est alimenté depuis la batterie par la ligne accessoire décrite dans la fiche
  [Faisceau électrique](../faisceau-modification/fiche.md).

---

## Points ouverts

- **Chaîne porte-câbles, à réception :** mesurer son pas et son rayon réels, puis prévoir le support de son embout
  sur la platine d'équipement.
- **Porte-fusibles :** relever les cotes du modèle reçu.
- **Visserie à vérifier :**
  - vis M6 × 14 dans un écrou à sertir posé ;
  - épaisseur réelle de la plaque de la platine de prises.
- **Logo :** perçage de la tôle et essai.

---

## Photos de réalisation

Ajoutées au fil de la fabrication (`photos/realisation-AAAA-MM-JJ-<sujet>.jpg`).
