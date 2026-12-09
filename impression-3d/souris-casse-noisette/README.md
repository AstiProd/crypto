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

## Régénérer / modifier le modèle

Le modèle est entièrement paramétrique (Python + manifold3d) :

```bash
pip install manifold3d trimesh numpy
python3 souris_casse_noisette.py                 # 250 mm
python3 souris_casse_noisette.py --hauteur 300   # autre hauteur
```
