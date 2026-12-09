# Souris casse-noisette 🐭

Une figurine de casse-noisette en forme de souris, dans le style lisse et monochrome
du modèle de référence. Elle mesure **25 cm de haut**, la taille d'un casse-noisette
décoratif classique.

![4 vues](apercus/souris_4_vues.png)

Détails : shako avec étoile en relief et pompon, visière, grandes oreilles rondes
creusées, museau pointu avec truffe, incisives, veste à brandebourgs, ceinture
à boucle, épaulettes, manchettes, bottes à revers et queue enroulée sur le socle.

## Fichiers

| Fichier | Contenu | Dimensions |
|---|---|---|
| `stl/souris_partie_1_corps.stl` | Socle, jambes, corps, bras, queue + tenon | Ø 100 × 167 mm |
| `stl/souris_partie_2_tete.stl` | Tête, oreilles, shako + logement du tenon | 70 × 56 × 93 mm |
| `stl/souris_casse_noisette_complete.stl` | Figurine en une seule pièce | Ø 100 × 250 mm |

**Version 2 pièces recommandée** : elle passe sur toutes les imprimantes courantes
(hauteur maxi 167 mm) et le museau s'imprime plus proprement. Le tenon est en
forme de « D » : la tête ne peut s'emboîter que dans le bon sens (museau vers l'avant).
Jeu de 0,25 mm, puis une goutte de colle cyanoacrylate.

![2 pièces](apercus/souris_2_pieces.png)

## Réglages d'impression conseillés (FDM, PLA)

| Réglage | Valeur |
|---|---|
| Matière | PLA mat blanc (comme le modèle de référence) |
| Buse / couche | 0,4 mm / 0,12 à 0,16 mm (plus fin = plus lisse sur la tête) |
| Parois | 3 |
| Remplissage | 10 à 15 % (gyroïde) |
| Supports | **Arborescents (tree)**, angle 50° |
| Adhérence | Bordure (*brim*) 5 mm pour la tête (petite base) |
| Orientation | Les deux pièces **debout**, telles qu'exportées |
| Filament | ≈ 145 g au total (corps ≈ 112 g, tête ≈ 32 g) |

Les supports ne servent qu'à quelques endroits : sous le museau et la mâchoire,
sous les mains et sous le bassin. La visière a un dessous à 45° pour s'imprimer
sans support.

**Autre taille** : mets simplement l'échelle à 40 % dans le trancheur pour une
figurine d'environ 10 cm comme sur la photo (dans ce cas, une imprimante résine
ou une buse de 0,2 mm donnera de meilleurs détails).

## Version 4 couleurs (AMS : gris, rouge, noir, blanc)

![couleurs](apercus/souris_couleurs_4_vues.png)

| Couleur | Éléments |
|---|---|
| **Gris** (filament 1) | tête, oreilles, revers des bottes, épaulettes |
| **Rouge** (filament 2) | veste, bras, bandeaux du shako, pompon |
| **Noir** (filament 3) | socle, bottes, pantalon, queue, ceinture, col, shako, visière, yeux, truffe |
| **Blanc** (filament 4) | intérieur des oreilles, incisives, étoile, brandebourgs, boucle, manchettes, gants |

Fichiers dans `couleurs/` :

| Fichier | Usage |
|---|---|
| `souris_couleurs_1_corps.3mf` | Corps, couleurs déjà affectées (plateau 1) |
| `souris_couleurs_2_tete.3mf` | Tête, couleurs déjà affectées (plateau 2) |
| `souris_couleurs_complete.3mf` | Figurine en une pièce (≥ 250 mm de hauteur utile) |
| `stl_par_couleur/*.stl` | Secours : un STL par couleur |

**Dans Bambu Studio / OrcaSlicer** : ouvre le .3mf. Chaque partie s'appelle
« Gris », « Rouge », « Noir » ou « Blanc » et elle est déjà réglée sur le filament
1, 2, 3 ou 4. Clique sur « Synchroniser les filaments de l'AMS » : si tes bobines
ne sont pas dans cet ordre, change simplement le filament de chaque partie dans
la liste des objets, ou fais la correspondance au moment de l'envoi à l'imprimante.

**Secours avec les STL** : sélectionne les 4 fichiers `corps_*.stl` en même temps et
glisse-les dans Bambu Studio. À la question « Charger comme un seul objet avec
plusieurs parties ? », réponds **Oui**, puis donne à chaque partie le filament
correspondant à son nom. Fais de même avec `tete_*.stl`.

Réglages conseillés pour la version couleurs :

- couche de **0,2 mm** (moins de couches, donc moins de changements de couleur) ;
- tour de purge activée (par défaut) ;
- clic droit sur l'objet → **Options de purge** → « Purger dans le remplissage des
  objets » : une bonne partie de la purge part dans l'intérieur du socle noir ;
- imprime le corps et la tête **sur deux plateaux séparés** (≈ 100 changements de
  moins qu'ensemble) ;
- mêmes supports arborescents et bordure que la version unie.

À prévoir : ≈ 175 g de filament dans la figurine (noir ≈ 95 g, rouge ≈ 50 g,
gris ≈ 22 g, blanc ≈ 9 g) et **≈ 750 changements de filament** au total (≈ 340 pour
le corps, ≈ 410 pour la tête). Ça ajoute plusieurs heures d'impression et une
quantité importante de purge : vérifie le résumé du trancheur avant de lancer.

## Régénérer / modifier le modèle

Le modèle est entièrement paramétrique (Python + manifold3d). Les couleurs se
changent dans le dictionnaire `PALETTE` du script :

```bash
pip install manifold3d trimesh numpy
python3 souris_casse_noisette.py                 # 250 mm
python3 souris_casse_noisette.py --hauteur 300   # autre hauteur
```
