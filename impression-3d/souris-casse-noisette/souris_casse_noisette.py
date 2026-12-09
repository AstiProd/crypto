"""
Souris casse-noisette : figurine pour impression 3D.

Style : formes tournées et lisses (comme un casse-noisette en bois),
shako avec étoile et pompon, veste à brandebourgs, ceinture, épaulettes,
grandes oreilles rondes de souris, museau pointu, incisives et queue
enroulée sur le socle.

Repère : Z vers le haut, l'avant de la figurine regarde vers -Y.
Unités : millimètres.

Utilisation :
    pip install manifold3d trimesh numpy
    python3 souris_casse_noisette.py            # hauteur 250 mm (défaut)
    python3 souris_casse_noisette.py --hauteur 180

Sorties (dans le dossier stl/) :
    souris_casse_noisette_complete.stl  une seule pièce
    souris_partie_1_corps.stl           socle, jambes, corps, bras (+ tenon)
    souris_partie_2_tete.stl            tête, oreilles, shako (+ mortaise)
"""

import argparse
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, OpType

Q = 96  # nombre de segments par cercle (lissage)
_ADD = OpType.Add

# ---------------------------------------------------------------- primitives


def sphere(c, r, q=Q):
    return Manifold.sphere(r, q).translate(c)


def ellipsoid(c, rx, ry, rz, q=Q):
    return Manifold.sphere(1.0, q).scale([rx, ry, rz]).translate(c)


def cyl(z0, z1, r0, r1=None, c=(0.0, 0.0), q=Q):
    r1 = r0 if r1 is None else r1
    return Manifold.cylinder(z1 - z0, r0, r1, q).translate([c[0], c[1], z0])


def hull(*parts):
    return Manifold.batch_hull(list(parts))


def capsule(p0, p1, r0, r1=None, q=64):
    r1 = r0 if r1 is None else r1
    return hull(sphere(p0, r0, q), sphere(p1, r1, q))


def revolve(profile, q=Q):
    """profile : liste de (rayon, z) dans le sens trigonométrique."""
    return CrossSection(np.array(profile, dtype=float)).revolve(q)


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rounded_box(c, size, r=0.6):
    sx, sy, sz = (s / 2 - r for s in size)
    pts = [
        sphere((c[0] + dx, c[1] + dy, c[2] + dz), r, 24)
        for dx in (-sx, sx)
        for dy in (-sy, sy)
        for dz in (-sz, sz)
    ]
    return hull(*pts)


def tube(points, r0, r1, q=48):
    """Tube lisse le long d'une polyligne, rayon dégressif r0 -> r1."""
    pts = np.asarray(points, dtype=float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    t = np.concatenate([[0.0], np.cumsum(seg)]) / seg.sum()
    radii = r0 + (r1 - r0) * t
    parts = [
        capsule(pts[i], pts[i + 1], radii[i], radii[i + 1], q)
        for i in range(len(pts) - 1)
    ]
    return Manifold.batch_boolean(parts, _ADD)


def union(parts):
    return Manifold.batch_boolean(list(parts), _ADD)


# ------------------------------------------------------------------ figurine
# Dimensions de conception : hauteur totale ~233 mm, remise à l'échelle ensuite.

TORSO_Y = 0.80  # le buste est ovale (moins profond que large)
TORSO_PROFILE = [  # (r, z)
    (0, 74), (20, 74), (23.5, 78), (24.5, 84), (23.5, 90), (21, 92),
    (20.5, 100), (21.5, 115), (22, 128), (21, 136), (18.5, 141),
    (12, 145), (0, 145),
]
_tz = np.array([p[1] for p in TORSO_PROFILE[1:-1]])
_tr = np.array([p[0] for p in TORSO_PROFILE[1:-1]])

HAT_PROFILE = [
    (0, 177.5), (14.6, 177.5), (15.5, 178.3), (15.5, 183.8), (14.8, 184.6),
    (15.9, 214.0), (17.0, 214.6), (17.2, 219.0), (16.5, 219.9),
    (12.5, 220.9), (0, 221.3),
]

Z_CUT = 146.5  # plan de séparation (haut du col), en unités de conception


def torso_front_y(x, z):
    r = float(np.interp(z, _tz, _tr))
    return -TORSO_Y * np.sqrt(max(r * r - x * x, 0.0))


def socle():
    return revolve([
        (0, 0), (44, 0), (46, 1.5), (46.5, 4), (46.5, 9), (45, 11.5),
        (42, 12.5), (40, 13), (39.5, 15.5), (38, 17.5), (36, 18), (0, 18),
    ])


def jambes():
    parts = []
    for s in (-1, 1):
        x = 10.5 * s
        # botte : tige + pointe arrondie
        parts.append(hull(cyl(17.5, 31, 8.0, c=(x, 0.5)),
                          ellipsoid((x, -7.5, 22.2), 6.8, 7.5, 4.6)))
        parts.append(cyl(30.5, 35, 8.6, 9.2, c=(x, 0.3)))          # revers
        parts.append(cyl(33, 77, 7.3, 8.3, c=(x, 0)))              # jambe
        # bande de pantalon côté extérieur
        stripe = cyl(36, 72, 8.2, 9.2, c=(x, 0)) ^ (
            box(x + 4, x + 11, -1.6, 1.6, 30, 80) if s > 0
            else box(x - 11, x - 4, -1.6, 1.6, 30, 80))
        parts.append(stripe)
    parts.append(ellipsoid((0, 0, 78), 20, 14, 9))                 # bassin
    return union(parts)


def buste():
    torso = revolve(TORSO_PROFILE).scale([1, TORSO_Y, 1])
    belt = revolve([(0, 92), (22.8, 92), (23.2, 92.6), (23.2, 98.4),
                    (22.8, 99), (0, 99)]).scale([1, TORSO_Y, 1])
    parts = [torso, belt]

    # boucle de ceinture
    yb = -23.2 * TORSO_Y
    buckle = rounded_box((0, yb - 0.6, 95.5), (11, 3, 8.5), 0.7)
    buckle = buckle - box(-3, 3, yb - 3, yb - 1.0, 93.5, 97.5)
    parts.append(buckle)

    # brandebourgs + boutons (veste de hussard)
    for z in (106, 114, 122, 130):
        cord = [(x, torso_front_y(x, z) + 0.3, z) for x in (-6, -3, 0, 3, 6)]
        parts.append(tube(cord, 1.3, 1.3, 32))
        for x in (-6, 6):
            parts.append(sphere((x, torso_front_y(x, z) + 0.7, z), 2.4, 48))

    # col montant + cou
    parts.append(cyl(140, Z_CUT, 12.5).scale([1, 0.85, 1]))
    parts.append(cyl(139, 161, 9.0))

    # épaulettes
    for s in (-1, 1):
        parts.append(ellipsoid((21.5 * s, 0, 139.5), 9.5, 8, 4.2))
    return union(parts)


def bras():
    parts = []
    for s in (-1, 1):
        sh = (24.5 * s, 0, 133)
        el = (26.5 * s, -1, 112)
        wr = (27.0 * s, -3, 98)
        parts.append(sphere(sh, 8.3, 64))
        parts.append(capsule(sh, el, 7.6, 7.0))
        parts.append(capsule(el, wr, 7.0, 6.6))
        parts.append(cyl(93.5, 98.5, 7.6, c=(27.0 * s, -3)))      # manchette
        parts.append(ellipsoid((27.0 * s, -3.5, 89), 6.0, 6.6, 7.8))  # main
    return union(parts)


def oreille(s):
    """Grande oreille ronde, creusée devant, inclinée vers l'extérieur."""
    ear = ellipsoid((0, 0, 0), 13.5, 13.5, 2.9)
    ear = ear - ellipsoid((0, 0, 2.5), 10.3, 10.3, 2.0)
    # z local -> -Y (face avant), puis inclinaison et ouverture
    ear = ear.rotate([90, 0, 0]).rotate([0, 20 * s, 0]).rotate([0, 0, 20 * s])
    return ear.translate([20.0 * s, 3, 183])


def tete():
    parts = [ellipsoid((0, 0, 167), 19, 17.5, 19.5)]                  # crâne

    # museau (mâchoire supérieure) + truffe
    parts.append(hull(ellipsoid((0, -8, 162), 10.5, 10, 8.5),
                      sphere((0, -26, 160), 5.0)))
    parts.append(sphere((0, -30, 161), 4.6))
    # mâchoire inférieure de casse-noisette
    parts.append(hull(ellipsoid((0, -6, 153.5), 9, 9, 6),
                      sphere((0, -22, 154.5), 3.6)))
    # incisives
    for s in (-1, 1):
        parts.append(rounded_box((1.7 * s, -25.8, 153.6), (3.1, 2.0, 4.4), 0.5))
    # yeux
    for s in (-1, 1):
        parts.append(sphere((7.5 * s, -14.9, 170.5), 3.0, 48))
    # oreilles
    parts += [oreille(-1), oreille(1)]
    return union(parts)


def shako():
    hat = revolve(HAT_PROFILE)
    # visière : dessous à 45° pour s'imprimer sans support
    visor = cyl(172.5, 177.5, 14, 19) + cyl(177.4, 179, 19)
    visor = visor ^ cyl(170, 185, 14, c=(0, -8))
    # étoile en relief qui épouse la forme du shako
    ang = np.radians(90 + np.arange(10) * 36)
    rad = np.where(np.arange(10) % 2 == 0, 7.5, 3.1)
    star2d = CrossSection(np.c_[rad * np.cos(ang), rad * np.sin(ang)])
    star = Manifold.extrude(star2d, 30).rotate([90, 0, 0]).translate([0, 0, 199])
    star = star ^ cyl(184.6, 214, 16.7, 17.8)
    # pompon
    pom = ellipsoid((0, 0, 226), 5.5, 5.5, 7) + cyl(219, 222.5, 4.5)
    return union([hat, visor, star, pom])


def queue():
    pts = [(0, 14, 84), (0, 21, 76), (0, 26, 62), (0, 29, 46), (0, 31, 32),
           (1.5, 32, 24)]
    n = 14
    th = np.radians(np.linspace(8, 185, n))
    rr = np.linspace(32.5, 21, n)
    r_tail = np.linspace(2.4, 1.6, n)
    for t, R, rt in zip(th, rr, r_tail):
        pts.append((R * np.sin(t), R * np.cos(t), 18 + rt - 0.5))
    return tube(pts, 3.0, 1.6, 40)


def figurine():
    return union([socle(), jambes(), buste(), bras(), tete(), shako(), queue()])


# ------------------------------------------------------------- assemblage

PEG_R, PEG_H, CLEAR = 4.0, 10.0, 0.25


def tenon(z, r, h, flat):
    """Tenon en D (détrompeur : il ne rentre que dans un sens)."""
    body = cyl(z, z + h - 0.6, r) + cyl(z + h - 0.6, z + h, r, r - 0.6)
    return body ^ box(-r - 1, r + 1, -flat, r + 1, z - 1, z + h + 1)


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=mesh.vert_properties[:, :3],
                           faces=mesh.tri_verts, process=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hauteur", type=float, default=250.0,
                    help="hauteur totale en mm (défaut 250)")
    ap.add_argument("--sortie", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "stl"))
    args = ap.parse_args()
    os.makedirs(args.sortie, exist_ok=True)

    fig = figurine()
    zmax = fig.bounding_box()[5]
    k = args.hauteur / zmax
    fig = fig.scale(k)
    z_cut = Z_CUT * k

    bas, haut = fig.split_by_plane([0, 0, -1], -z_cut)
    bas = bas + tenon(z_cut - 0.4, PEG_R, PEG_H + 0.4, 3.0)
    haut = haut - tenon(z_cut - 1, PEG_R + CLEAR, PEG_H + 1 + 1.0, 3.0 + CLEAR)
    # la tête s'imprime debout : on la pose sur le plateau
    haut = haut.translate([0, 0, -z_cut])

    outputs = {
        "souris_casse_noisette_complete.stl": fig,
        "souris_partie_1_corps.stl": bas,
        "souris_partie_2_tete.stl": haut,
    }
    for name, m in outputs.items():
        tm = to_trimesh(m)
        path = os.path.join(args.sortie, name)
        tm.export(path)
        bb = tm.bounds
        print(f"{name}: {len(tm.faces)} triangles, étanche={tm.is_watertight}, "
              f"pièces={len(m.decompose())}, volume={tm.volume / 1000:.1f} cm3, "
              f"dimensions={np.round(bb[1] - bb[0], 1)} mm")
    print(f"échelle={k:.4f}, coupe à z={z_cut:.1f} mm")


if __name__ == "__main__":
    main()
