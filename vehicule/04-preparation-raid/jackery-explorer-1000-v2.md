# Jackery Explorer 1000 v2 — Fiche technique

**Statut :** candidate pour la batterie nomade (préférence de DrZoid le 2026-12-16), pas achetée.  
**Sources :** manuel utilisateur EU (JE-1000D, version du 2026-02-02), FAQ et centre d'aide Jackery ; vérifié le
2026-12-16. Liens en bas de page.

---

## Pourquoi elle

Comparée à une vingtaine de stations de 250 Wh à 1,1 kWh, elle remplit les critères du projet :

- 1 kWh en **LFP** ;
- recharge sur le 12 V de la voiture limitée à **8 A**, ce que la dynamo de la 403 peut fournir en plus de la
  voiture ;
- **entrée DC et prise allume-cigare séparées**, et Jackery écrit noir sur blanc que la prise allume-cigare reste
  active pendant une recharge : la glacière peut rester branchée sur la station en roulant ;
- la moins chère des stations de 1 kWh relevées.

---

## Général

| Caractéristique | Valeur |
|---|---|
| Modèle | Jackery Explorer 1000 v2 — **JE-1000D** |
| Chimie | **LFP** (LiFePO4) |
| Capacité | **1 070 Wh** (30,4 Ah / 35,2 V) |
| Durée de vie | 4 000 cycles à plus de 70 % de capacité |
| Poids | ~**10,8 kg** |
| Dimensions | **327 × 224 × 247 mm** (18,1 L) |
| Connexion | Wi-Fi et Bluetooth, appli Jackery |
| Garantie | 3 ans, + 2 ans en enregistrant le produit (achat chez Jackery ou un revendeur agréé) |

---

## Ports

| Port | Rôle | Détail |
|---|---|---|
| **Car Port** (allume-cigare) | sortie 12 V | **12 V / 10 A** (120 W) |
| **2 × DC8020** (« DC Input », côté droit) | entrée voiture et solaire | voir « Recharge » ; connecteur détaillé plus bas |
| 2 × sortie CA | 230 V | 1 500 W continu, 3 000 W en pointe |
| USB-C1 | sortie | 30 W max |
| USB-C2 | sortie | 100 W max |
| USB-A | sortie | 18 W max |
| Entrée CA | recharge secteur | 220-240 V, 10 A max |

> ℹ️ Les USB-C sont des **sorties seulement** : pas de recharge par USB-C.

---

## Recharge

| Source | Détail |
|---|---|
| **Voiture (12 V)** | prises DC8020, **12-16 V, 8 A max, même en utilisant les deux prises** ; recharge complète en **~12 h** |
| Solaire | prises DC8020, 16-60 V, 10,5 A par prise, 21 A / 400 W pour les deux |
| Secteur | 220-240 V ; mode « Emergency Charging » (recharge rapide, dans l'appli) |

- 8 A sous 12 V font environ **100 W** (calculé).
- Jackery demande de **démarrer le moteur avant de brancher** la recharge voiture.
- **Voiture et solaire en même temps : impossible** (FAQ Jackery).
- Le courant de recharge voiture **ne se règle pas**. Le mode « Quiet Charging » de l'appli baisse la puissance de
  charge, mais le manuel ne dit pas s'il agit sur la recharge voiture.

---

## Recharger et alimenter en même temps

Oui, écrit par Jackery (FAQ « Explorer 1000 v2 Basic Information », mise à jour du 2026-10-15) :

> « Maximum DC output (car charging port output) power during simultaneous charging and discharging: 12V, 10A,
> Max. 120W »

Jackery définit sa recharge « pass-through » comme incluant la recharge sur l'allume-cigare d'une voiture.

Réserves de Jackery, dans son centre d'aide (mis à jour le 2026-12-06) :

- « Do not charge and discharge the power station at the same time for extended periods, as this may cause
  overheating » : il déconseille de recharger et d'alimenter longtemps en même temps, par risque de surchauffe ;
- « It is recommended to pause charging on bumpy roads » : faire une pause dans la recharge sur route cahoteuse.

---

## Le connecteur DC8020

**Format.** Fiche cylindrique (type « jack d'alimentation ») de **8 mm**, utilisée par Jackery sur ses modèles
récents (gamme v2, gamme Plus). Le nom suit la convention « diamètre extérieur 8,0 mm, broche de 2,0 mm » ; une
fiche de câble tiers l'annonce en « DC 8 mm × 2,0 mm ». Jackery ne publie pas les cotes.

- À ne pas confondre avec le **DC7909** (7,9 mm, broche de 0,9 mm), de l'ancienne gamme Jackery et d'autres
  marques : il existe des adaptateurs entre les deux. D'après un guide Jackery (lu en résumé seulement), on les
  reconnaît à l'intérieur de la prise, noir pour le DC7909 et argenté pour le DC8020.

**En roulant sur piste : pas fiable seul.**

- C'est une fiche à emboîtement, **sans verrou** (déduit du type de connecteur ; Jackery n'en dit rien).
- Le manuel **interdit** la recharge voiture sur route cahoteuse : « If the vehicle is running on bumpy roads, it is
  forbidden to use the car charger in case it burns due to a poor connection ». Le risque visé est l'échauffement
  d'un faux contact.
- Sur les forums, des utilisateurs rapportent des fiches 12 V qui se déboîtent avec les vibrations.

**Pistes pour la tenir** (idées à valider, rien d'essayé) :

- tenir la fiche DC8020 par une bride ou une sangle élastique qui la pousse dans la prise, et laisser une boucle
  de câble sans tension ;
- ranger la station prises vers le haut, sanglée ;
- garder le bout DC8020 court, et mettre un **connecteur verrouillé** (Anderson, XT60, Deutsch…) entre ce bout et
  le câble du faisceau ;
- surveiller l'échauffement de la fiche aux premiers essais.

**Où le trouver :**

- **Câble de charge voiture Jackery** (2 m, allume-cigare → DC8020, vendu à part ; un revendeur le donne pour
  12 V / 10 A). Pour un câble sur mesure, le plus simple est d'acheter celui-ci et de couper la fiche
  allume-cigare.
- Adaptateurs Jackery DC8020 ↔ DC7909 (donné pour 14 A par un revendeur) et DC8020 → USB-C.
- Câbles et rallonges tiers « DC8020 » ou « DC 8 mm » sur les sites marchands : bien vérifier qu'il s'agit du
  DC8020 et pas du DC7909.

---

## Dans la 403

Montage prévu (DrZoid, 2026-12-16) : **câble dédié tiré du faisceau** vers une prise DC8020, et **glacière branchée
sur le Car Port** de la station.

- **Courant pris à la dynamo** : 8 A au plus, sans réglage. Avec l'allumage (~3-4 A), cela fait ~11-12 A sur les
  20 A de la dynamo, de jour (estimation). Ne pas recharger phares allumés.
- **Bilan en roulant** : ~100 W en entrée ; une glacière à compresseur tire 40-60 W quand elle tourne (moins en
  moyenne) ; il reste ~40-60 W pour recharger (estimation, consommation de la glacière pas encore relevée).
- **Tension à l'entrée** : la station recharge entre 12 et 16 V. Avec 8 A, la chute de tension dans le câble compte :
  pour 3 m de câble (6 m aller-retour), environ 0,6 V en 1,5 mm² et 0,35 V en 2,5 mm² (calculé). Section, fusible
  et éventuel relais (recharge seulement quand la dynamo débite) : à traiter dans le faisceau (`/faisceau`).
- **Chaleur** : recharge entre 0 et 45 °C, utilisation entre -10 et 45 °C. Le manuel demande de ne pas l'exposer
  « in vehicle under high heat » et de la recharger dans un endroit ventilé. Au Maroc, la garder à l'ombre et
  ventilée ; la station suspend la recharge en cas de surchauffe (alerte à l'écran) et reprend une fois refroidie.
- **Mode économie d'énergie** (actif par défaut) : il coupe toutes les sorties au bout de 12 h si la prise
  allume-cigare débite 2 W ou moins. Le désactiver pour la glacière : appui long sur le bouton AC et le bouton
  principal. La station s'éteint aussi après 2 h sans charge ni décharge (réglable dans l'appli).

---

## Prix

- ~449 € (relevé dans un article de Labo Maison, page non lue ; prix non vérifié en boutique), plus le câble de
  charge voiture vendu à part.
- Prix sur la boutique Jackery France : à relever (page bloquée à la lecture automatique le 2026-12-16).

---

## Sources

- [Manuel utilisateur EU, JE-1000D](https://cdn.solarpowersupply.eu/files/Jackery_Explorer_1000_v2_User_Manual-20260202.pdf)
- [FAQ « Explorer 1000 v2 Basic Information »](https://www.jackery.com/blogs/jackery-faqs/explorer-1000-v2-basic-information)
  (mise à jour du 2026-10-15)
- [Définition de la recharge pass-through](https://faq.jackery.com/hc/en-us/articles/52357147546395) (2026-07-14)
- [Recharge voiture qui ne fonctionne pas, Explorer 1000 v2](https://faq.jackery.com/hc/en-us/articles/52528074826139)
  (2026-12-06)
- [Câble de charge voiture Jackery](https://www.jackery.com/products/car-charging-cable),
  [fiche revendeur, câble 2 m DC8020](https://euronics.ie/products/jackery-car-charging-cable-2m-dc8020-21-0006-000063),
  [adaptateur DC8020 → DC7909](https://euronics.ie/products/jackery-dc8020-to-dc7909-adapter-21-0006-000080)
- [Guide des câbles Jackery](https://uk.jackery.com/blogs/buying-guide/jackery-cable-complete-guide-different-connectors-explained)
- Forum : [fiche 12 V qui se déboîte (Overland Bound)](https://www.overlandbound.com/forums/goto/post?id=651314)
