# Souris casse-noisette 🐭

Une figurine de casse-noisette en forme de souris, haute de **25 cm** (taille d'un
casse-noisette décoratif classique). Elle est optimisée pour la **Bambu Lab P2S + AMS**.

![couleurs](apercus/souris_couleurs_4_vues.png)

## Fichiers

| Dossier / fichier | Contenu |
|---|---|
| `couleurs/souris_couleurs_2_pieces.3mf` | **Le projet à ouvrir** : corps sur le plateau 1, tête sur le plateau 2, réglages compris |
| `couleurs/souris_couleurs_1_corps.3mf` | Corps seul en 4 couleurs |
| `couleurs/souris_couleurs_2_tete.3mf` | Tête seule en 4 couleurs |
| `couleurs/souris_couleurs_complete.3mf` | Figurine en une pièce (250 mm, demande plus de supports) |
| `couleurs/stl_par_couleur/` | Secours : un STL par couleur |
| `stl/` | Version unie (une seule couleur), complète ou en 2 pièces |

La **version en 2 pièces** donne le plus beau résultat : chaque pièce est orientée au
mieux, et la tête a ses propres réglages fins. Le tenon en « D » ne rentre que
dans le bon sens. Ajoute une goutte de colle cyanoacrylate.

Dans `souris_couleurs_2_pieces.3mf`, imprime le plateau 1 (bouton « Imprimer la
plaque »), puis le plateau 2. Chaque plateau a sa propre tour de purge, et elle
reste basse.

**Pourquoi pas les deux pièces côte à côte sur le même plateau ?** Elles y
tiennent, mais ce n'est pas plus rapide. À chaque couche, la machine doit passer
par toutes les couleurs des deux pièces réunies. Exemple : du noir sur le corps et
du gris + rouge sur la tête font 2 changements, au lieu d'un seul si les pièces
sont imprimées séparément.

| En 0,16 mm | Changements de couleur |
|---|---|
| Corps puis tête, sur 2 plateaux | ≈ 960 |
| Côte à côte, sur 1 plateau | ≈ 1 080 |

En plus, sur un même plateau la tête doit passer en 0,16 mm (la tour de purge
impose la même hauteur de couche à tous les objets). Et si la tête, haute et
étroite, se décroche, elle gâche aussi le corps.

## Couleurs ↔ emplacements de l'AMS

| AMS | Filament | Éléments |
|---|---|---|
| A1 | **Rouge** | veste, bras, bandeaux du shako, pompon |
| A2 | **Gris** | tête, oreilles, épaulettes, revers des bottes |
| A3 | **Blanc** | intérieur des oreilles, incisives, étoile, brandebourgs, boucle, manchettes, gants |
| A4 | **Noir** | socle, bottes, culotte, queue, ceinture, col, shako, visière, yeux, truffe |

Dans Bambu Studio, clique sur **Synchroniser** (filaments de l'AMS) : les parties
« Rouge, Gris, Blanc, Noir » sont déjà sur les filaments 1, 2, 3 et 4.

## Ce qui est optimisé dans le modèle

- **Courbes lisses** : 1 facette tous les 0,45 mm, 2° maximum entre deux facettes.
  L'imprimante ne peut plus reproduire les facettes.
- **Presque aucun support** : les dessous sont dessinés à 45° maximum (culotte,
  mains, manchettes, ceinture, boucle, épaulettes, cou, revers, bord du shako,
  queue à moitié enfoncée dans le socle).
  - Le **corps s'imprime sans aucun support**. Seul reste un petit pont invisible
    entre les jambes.
  - La **tête** n'a besoin d'un petit support que sous la truffe et le bout du
    museau, à un endroit qui ne se voit pas de face.
- **Tête stable** : la mâchoire de casse-noisette a un fond plat posé sur le
  plateau. L'empreinte passe de 2,9 à 5,2 cm², et une bordure (*brim*) de 5 mm
  est ajoutée.
- **Couleurs regroupées** : tout le bas du corps est noir, ce qui limite les
  changements de filament.

## Réglages déjà enregistrés dans les .3mf

| Réglage | Corps | Tête |
|---|---|---|
| Hauteur de couche | 0,16 mm | **0,12 mm** (visage et chapeau plus fins) |
| Parois | 3 | 3 |
| Remplissage | 15 % gyroïde | 15 % gyroïde |
| Couture | au dos | au dos |
| Vitesse paroi extérieure | 100 mm/s | 100 mm/s |
| Supports | aucun | arborescents, depuis le plateau uniquement |
| Bordure | — | 5 mm |
| Purge | dans le remplissage | dans le remplissage et les supports |

Tu peux les modifier dans Bambu Studio : clique sur l'icône de réglages de l'objet
dans la liste. Choisis comme base le profil **0.16mm Optimal** (ou 0.12 Fine) de
la P2S, plateau texturé PEI.

## Pour une finition parfaite

1. **Filament sec** : 30 % d'humidité dans l'AMS, c'est correct pour du PLA. Si
   tu vois des fils ou de petites bulles, sèche les bobines 6 à 8 h à 50-55 °C
   (fonction séchage de l'AMS).
2. **Ne baisse pas les volumes de purge** : avec du blanc à côté du rouge et du
   noir, une purge trop faible donne des traînées roses ou grises sur le blanc.
3. Laisse la **tour de purge** activée, et place-la à l'arrière du plateau.
4. Option : dans « Qualité », active la **couture en biseau** (*scarf seam*) pour
   rendre la couture presque invisible.
5. Option : **hauteur de couche variable → Adaptatif** sur la tête, pour réduire
   encore les marches sur le haut du crâne et le dessus du chapeau.

## À prévoir

- Environ **175 g de filament** dans la figurine (noir ≈ 95 g, rouge ≈ 50 g,
  gris ≈ 22 g, blanc ≈ 9 g), plus la purge.
- Environ **1 130 changements de couleur** avec ces réglages (corps ≈ 440 en
  0,16 mm, tête ≈ 690 en 0,12 mm). Ça ajoute plusieurs heures d'impression et
  une quantité importante de purge : vérifie le résumé de Bambu Studio avant de
  lancer.
- Pour aller plus vite avec moins de déchets : passe la tête en 0,16 mm
  (≈ 520 changements au lieu de 690), au prix de marches un peu plus visibles
  sur les arrondis.

## Version unie

![4 vues](apercus/souris_4_vues.png)
![2 pièces](apercus/souris_2_pieces.png)

Si tu imprimes en une seule couleur, utilise les STL du dossier `stl/` avec les
mêmes réglages. **Autre taille** : à 40 % d'échelle, la figurine fait environ 10 cm.

## Régénérer / modifier le modèle

Le modèle est entièrement paramétrique (Python + manifold3d). Les couleurs se
changent dans `PALETTE`, les emplacements de l'AMS dans `FILAMENTS`, et les
réglages d'impression dans `REGLAGES_*` :

```bash
pip install manifold3d trimesh numpy
python3 souris_casse_noisette.py                 # 250 mm
python3 souris_casse_noisette.py --hauteur 300   # autre hauteur
```
