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

Sorties :
    stl/       version unie (1 couleur) : complète ou en 2 pièces
    couleurs/  version 4 couleurs pour AMS (gris, rouge, noir, blanc) :
               fichiers .3mf prêts pour Bambu Studio / OrcaSlicer
               + un STL par couleur (stl_par_couleur/) en secours
"""

import argparse
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, OpType

# Résolution des courbes : 1 segment tous les ~0,45 mm, 2° maxi entre facettes
# (assez fin pour que l'imprimante ne « voie » plus les facettes).
EDGE, MAX_SEG, MIN_SEG = 0.45, 180, 32
_ADD = OpType.Add


def seg(r):
    n = int(np.ceil(2 * np.pi * r / EDGE / 4.0)) * 4
    return int(np.clip(n, MIN_SEG, MAX_SEG))

# ---------------------------------------------------------------- primitives


def sphere(c, r, q=None):
    return Manifold.sphere(r, q or seg(r)).translate(c)


def ellipsoid(c, rx, ry, rz, q=None):
    return Manifold.sphere(1.0, q or seg(max(rx, ry, rz))).scale([rx, ry, rz]).translate(c)


def cyl(z0, z1, r0, r1=None, c=(0.0, 0.0), q=None):
    r1 = r0 if r1 is None else r1
    return Manifold.cylinder(z1 - z0, r0, r1, q or seg(max(r0, r1))).translate(
        [c[0], c[1], z0])


def hull(*parts):
    return Manifold.batch_hull(list(parts))


def capsule(p0, p1, r0, r1=None, q=None):
    r1 = r0 if r1 is None else r1
    return hull(sphere(p0, r0, q), sphere(p1, r1, q))


def revolve(profile, q=None):
    """profile : liste de (rayon, z) dans le sens trigonométrique."""
    q = q or seg(max(r for r, _ in profile))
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


def tube(points, r0, r1, q=None):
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
# Chaque élément est un solide nommé ; la palette lui donne une couleur.

TORSO_Y = 0.80  # le buste est ovale (moins profond que large)
TORSO_PROFILE = [  # (r, z)
    (0, 74), (20, 74), (23.5, 78), (24.5, 84), (23.5, 90), (21, 92),
    (20.5, 100), (21.5, 115), (22, 128), (21, 136), (18.5, 141),
    (12, 145), (0, 145),
]
_tz = np.array([p[1] for p in TORSO_PROFILE[1:-1]])
_tr = np.array([p[0] for p in TORSO_PROFILE[1:-1]])

HAT_PROFILE = [
    (0, 177.5), (14.6, 177.5), (15.5, 178.5), (15.5, 183.8), (14.8, 184.6),
    (15.9, 213.5), (17.0, 214.6), (17.2, 219.0), (16.5, 219.9),
    (12.5, 220.9), (0, 221.3),
]

Z_CUT = 146.5  # plan de séparation (haut du col), en unités de conception


def torso_front_y(x, z):
    r = float(np.interp(z, _tz, _tr))
    return -TORSO_Y * np.sqrt(max(r * r - x * x, 0.0))


def oreille(s, lining=False):
    """Grande oreille ronde, creusée devant, inclinée vers l'extérieur.
    lining=True renvoie seulement le fond du creux (intérieur de l'oreille)."""
    lens = ellipsoid((0, 0, 0), 13.5, 13.5, 2.9)
    dish = ellipsoid((0, 0, 2.5), 10.3, 10.3, 2.0)
    if lining:
        shell = lens ^ ellipsoid((0, 0, 2.5 - 1.2), 10.3, 10.3, 2.0)
        ear = (shell ^ cyl(-5, 5, 9.8)) - dish
    else:
        ear = lens - dish
    # z local -> -Y (face avant), puis inclinaison et ouverture
    ear = ear.rotate([90, 0, 0]).rotate([0, 20 * s, 0]).rotate([0, 0, 20 * s])
    return ear.translate([20.0 * s, 3, 183])


def elements():
    """Tous les éléments de la figurine : {nom: solide}.

    Conçus pour l'impression debout : presque toutes les surfaces vers le bas
    sont à 45° ou moins, pour éviter les supports (et leurs traces)."""
    e = {}
    e["socle"] = revolve([
        (0, 0), (44.5, 0), (46, 1.5), (46.5, 4), (46.5, 9), (45, 11.5),
        (42, 12.5), (40, 13), (39.5, 15.5), (38, 17.5), (36, 18), (0, 18),
    ])

    bottes, revers, jambes, bandes = [], [], [], []
    for s in (-1, 1):
        x = 10.5 * s
        # pointe de botte assez enfoncée dans le socle : pas de surplomb
        bottes.append(hull(cyl(17.5, 31, 8.0, c=(x, 0.5)),
                           ellipsoid((x, -7.5, 21.0), 6.8, 7.5, 4.6)))
        # revers avec chanfrein à 45° en dessous
        revers.append(cyl(29.7, 30.5, 8.0, 8.6, c=(x, 0.3)) +
                      cyl(30.5, 35, 8.6, 9.2, c=(x, 0.3)))
        jambes.append(cyl(33, 77, 7.3, 8.3, c=(x, 0)))
        side = box(x + 4, x + 11, -1.6, 1.6, 30, 80) if s > 0 else \
            box(x - 11, x - 4, -1.6, 1.6, 30, 80)
        bandes.append((cyl(35.2, 36, 7.35, 8.2, c=(x, 0)) +
                       cyl(36, 72, 8.2, 9.2, c=(x, 0))) ^ side)
    e["bottes"], e["revers_bottes"] = union(bottes), union(revers)
    e["jambes"], e["bandes"] = union(jambes), union(bandes)
    # culotte : relie les jambes au bas de la veste sans dessous à plat
    e["bassin"] = hull(cyl(63, 64, 8.0, c=(-10.5, 0)), cyl(63, 64, 8.0, c=(10.5, 0)),
                       cyl(74, 75.5, 20).scale([1, TORSO_Y, 1]))

    e["veste"] = revolve(TORSO_PROFILE).scale([1, TORSO_Y, 1])
    # ceinture : chanfrein à 45° dessous
    e["ceinture"] = revolve([(0, 91), (21.6, 91), (23.2, 92.6), (23.2, 98.4),
                             (22.8, 99), (0, 99)]).scale([1, TORSO_Y, 1])
    yb = -23.2 * TORSO_Y
    buckle = hull(rounded_box((0, yb - 0.6, 96.0), (11, 3, 7.9), 0.7),
                  rounded_box((0, yb + 1.5, 89.4), (11, 1.0, 0.8), 0.3))
    e["boucle"] = buckle - box(-3, 3, yb - 3, yb - 1.0, 94.0, 98.0)
    deco = []
    for z in (106, 114, 122, 130):
        cord = [(x, torso_front_y(x, z) + 0.3, z) for x in (-6, -3, 0, 3, 6)]
        deco.append(tube(cord, 1.3, 1.3))
        for x in (-6, 6):
            deco.append(sphere((x, torso_front_y(x, z) + 0.7, z), 2.4))
    e["brandebourgs"] = union(deco)
    e["col"] = cyl(140, Z_CUT, 12.5).scale([1, 0.85, 1])
    # cou : s'évase vers la tête (plus de « dessous de tête » en surplomb)
    # et donne à la tête une base large et stable sur le plateau
    e["cou"] = cyl(139, 161, 9.0) + hull(
        cyl(Z_CUT, Z_CUT + 0.5, 1.0).scale([10.5, 9.6, 1]),
        cyl(153.0, 153.5, 1.0).scale([13.2, 12.0, 1]))
    epaulettes = []
    for s in (-1, 1):
        top = ellipsoid((21.5 * s, 0, 139.5), 9.5, 8, 4.2) ^ \
            box(-40, 40, -20, 20, 139.5, 150)
        epaulettes.append(hull(top, ellipsoid((21.5 * s, 0, 135.3), 5.5, 4.5, 0.5)))
    e["epaulettes"] = union(epaulettes)

    bras, manchettes, mains = [], [], []
    for s in (-1, 1):
        sh, el, wr = (24.5 * s, 0, 133), (26.5 * s, -1, 112), (27.0 * s, -3, 98)
        bras += [sphere(sh, 8.3), capsule(sh, el, 7.6, 7.0),
                 capsule(el, wr, 7.0, 6.6),
                 # appui de la main contre la hanche : descend à 45° dans la
                 # veste, sinon le bas du gant commence dans le vide
                 hull(sphere((27.0 * s, -3.5, 85.0), 3.4),
                      sphere((22.0 * s, -3.5, 80.0), 2.6))]
        manchettes.append(cyl(91.5, 93.5, 5.6, 7.6, c=(27.0 * s, -3)) +
                          cyl(93.5, 98.5, 7.6, c=(27.0 * s, -3)))
        # main en goutte : le dessous s'imprime sans support
        mains.append(hull(ellipsoid((27.0 * s, -3.5, 89.5), 6.0, 6.6, 6.5),
                          sphere((27.0 * s, -3.5, 85.0), 3.4)))
    e["bras"], e["manchettes"], e["mains"] = \
        union(bras), union(manchettes), union(mains)

    # mâchoire de casse-noisette : bloc à fond plat, posé sur le plateau
    machoire = hull(ellipsoid((0, -6, 153.5), 9, 9, 6),
                    rounded_box((0, -21, 151.5), (12, 6, 10), 1.5),
                    box(-6.5, 6.5, -22, -3, Z_CUT, Z_CUT + 1))
    machoire = machoire ^ box(-30, 30, -40, 30, Z_CUT, 200)
    e["crane"] = union([
        ellipsoid((0, 0, 167), 19, 17.5, 19.5),
        hull(ellipsoid((0, -8, 162), 10.5, 10, 8.5), sphere((0, -26, 160), 5.0)),
        machoire,
    ])
    e["truffe"] = sphere((0, -30, 161), 4.6)
    e["incisives"] = union([rounded_box((1.7 * s, -24.9, 153.6), (3.1, 2.0, 4.4), 0.5)
                            for s in (-1, 1)])
    e["yeux"] = union([sphere((7.5 * s, -14.9, 170.5), 3.0) for s in (-1, 1)])
    e["oreilles"] = union([oreille(-1), oreille(1)])
    e["interieur_oreilles"] = union([oreille(-1, True), oreille(1, True)])

    hat = revolve(HAT_PROFILE)
    e["shako"] = hat
    e["bandeaux_shako"] = hat ^ (box(-30, 30, -30, 30, 170, 184.6) +
                                 box(-30, 30, -30, 30, 213.5, 230))
    visor = cyl(172.5, 177.5, 14, 19) + cyl(177.4, 179, 19)
    e["visiere"] = visor ^ cyl(170, 185, 14, c=(0, -8))
    ang = np.radians(90 + np.arange(10) * 36)
    rad = np.where(np.arange(10) % 2 == 0, 7.5, 3.1)
    star2d = CrossSection(np.c_[rad * np.cos(ang), rad * np.sin(ang)])
    star = Manifold.extrude(star2d, 30).rotate([90, 0, 0]).translate([0, 0, 199])
    e["etoile"] = star ^ cyl(184.6, 214, 16.7, 17.8)
    e["pompon"] = ellipsoid((0, 0, 226), 5.5, 5.5, 7) + cyl(219, 222.5, 4.5)

    pts = [(0, 14, 84), (0, 21, 76), (0, 26, 62), (0, 29, 46), (0, 31, 32),
           (1.5, 32, 24)]
    n = 14
    for t, R, rt in zip(np.radians(np.linspace(8, 185, n)),
                        np.linspace(32.5, 21, n), np.linspace(2.4, 1.6, n)):
        # queue à moitié enfoncée dans le socle : pas de surplomb dessous
        pts.append((R * np.sin(t), R * np.cos(t), 18 + 0.45 * rt))
    e["queue"] = tube(pts, 3.0, 1.6)
    return e


# Ordre de priorité : un élément placé avant « gagne » là où deux éléments
# se recouvrent (ex. le bandeau rouge prend le dessus sur le shako noir).
PRIORITE = [
    "yeux", "truffe", "incisives", "etoile", "pompon", "bandeaux_shako",
    "visiere", "shako", "brandebourgs", "boucle", "manchettes", "mains",
    "epaulettes", "ceinture", "col", "crane", "interieur_oreilles", "oreilles",
    "cou", "veste", "bras", "revers_bottes", "bandes", "bassin", "jambes",
    "bottes", "queue", "socle",
]

# Couleurs de l'AMS, numéro = emplacement (A1 rouge, A2 gris, A3 blanc, A4 noir)
# = numéro de filament dans Bambu Studio.
FILAMENTS = {"rouge": 1, "gris": 2, "blanc": 3, "noir": 4}
TEINTES = {"gris": "#8E9196", "rouge": "#C8102E", "noir": "#1E1E1E",
           "blanc": "#F2F0EB"}

PALETTE = {
    # tête de souris
    "crane": "gris", "cou": "gris", "oreilles": "gris",
    "interieur_oreilles": "blanc", "yeux": "noir", "truffe": "noir",
    "incisives": "blanc",
    # shako
    "shako": "noir", "visiere": "noir", "bandeaux_shako": "rouge",
    "pompon": "rouge", "etoile": "blanc",
    # veste
    "veste": "rouge", "bras": "rouge", "brandebourgs": "blanc",
    "ceinture": "noir", "boucle": "blanc", "col": "noir",
    "epaulettes": "gris", "manchettes": "blanc", "mains": "blanc",
    # bas du corps (couleurs groupées pour limiter les changements de filament)
    "bassin": "noir", "jambes": "noir", "bandes": "noir",
    "revers_bottes": "gris", "bottes": "noir", "queue": "noir",
    "socle": "noir",
}


def figurine():
    return union(elements().values())


def zones_couleur(elems, palette=PALETTE):
    """Découpe la figurine en volumes disjoints, un par couleur."""
    assert set(PRIORITE) == set(elems) == set(palette)
    deja = Manifold()
    zones = {}
    for nom in PRIORITE:
        part = elems[nom] - deja
        c = palette[nom]
        zones[c] = zones[c] + part if c in zones else part
        deja = deja + elems[nom]
    return zones


# ------------------------------------------------------------- assemblage

PEG_R, PEG_H, CLEAR = 4.0, 10.0, 0.25


def tenon(z, r, h, flat):
    """Tenon en D (détrompeur : il ne rentre que dans un sens)."""
    body = cyl(z, z + h - 0.6, r) + cyl(z + h - 0.6, z + h, r, r - 0.6)
    return body ^ box(-r - 1, r + 1, -flat, r + 1, z - 1, z + h + 1)


def nettoyer(m, vmin=0.5):
    """Retire les miettes (< vmin mm3) créées par les découpes."""
    keep = [p for p in m.decompose() if p.volume() >= vmin]
    return union(keep) if keep else Manifold()


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=mesh.vert_properties[:, :3],
                           faces=mesh.tri_verts, process=True)


def couper(m, k, z_cut, peg=None):
    """Renvoie (bas, haut) mis à l'échelle ; haut posé à z=0."""
    m = m.scale(k)
    bas, haut = m.split_by_plane([0, 0, -1], -z_cut)
    # retire la « peau » de mâchoire posée pile sur le plan de coupe
    bas = bas.trim_by_plane([0, 0, -1], -(z_cut - 0.001))
    if peg == "tenon":
        bas = bas + tenon(z_cut - 0.4, PEG_R, PEG_H + 0.4, 3.0)
    # mortaise avec plafond conique (pas de pont à plat dans le trou)
    top = z_cut + PEG_H + 1.0
    hole = tenon(z_cut - 1, PEG_R + CLEAR, PEG_H + 2.0, 3.0 + CLEAR) + \
        cyl(top, top + PEG_R, PEG_R + CLEAR, 0.2)
    haut = haut - hole
    return nettoyer(bas), nettoyer(haut.translate([0, 0, -z_cut]))


# ------------------------------------------------------------ export 3MF
# Format Bambu Studio / OrcaSlicer : un objet par pièce, une « partie » par
# couleur, chacune déjà affectée à son filament (1 gris, 2 rouge, 3 noir,
# 4 blanc).

_NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
       'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
       'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
       'requiredextensions="p"')


def _uuid(i):
    import uuid
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"souris-casse-noisette/{i}"))


def _mesh_xml(tm):
    v = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>'
                for x, y, z in tm.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tm.faces)
    return f"<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh>"


PLATEAU = 256.0   # plateau de la P2S : 256 × 256 mm


def centre_plateau(i, n):
    """Centre du plateau i (1, 2, …) dans la scène de Bambu Studio : les n
    plateaux y sont rangés en grille, séparés d'1/5 de plateau."""
    cols = int(np.ceil(np.sqrt(n) - 1e-9))
    pas = PLATEAU * 1.2
    return ((i - 1) % cols * pas + PLATEAU / 2,
            -((i - 1) // cols) * pas + PLATEAU / 2)


def ecrire_3mf(path, objets, titre, noms_plateaux=None):
    """objets : liste de (nom, [(nom_partie, couleur, trimesh)], plateau, réglages).
    plateau : numéro du plateau (1, 2, …) ; l'objet est centré dessus.
    réglages : options d'impression propres à l'objet (clés Bambu Studio)."""
    import zipfile
    from xml.sax.saxutils import quoteattr

    n_plateaux = max(o[2] for o in objets)
    files, rels, res, items, cfg_obj, assemble = {}, [], [], [], [], []
    plates = {i: [] for i in range(1, n_plateaux + 1)}
    next_id = 1
    for n, (nom, parties, plateau, reglages) in enumerate(objets, start=1):
        px, py = centre_plateau(plateau, n_plateaux)
        sub_path = f"/3D/Objects/object_{n}.model"
        sub_objs, comps, cfg_parts = [], [], []
        for pnom, couleur, tm in parties:
            pid = next_id
            next_id += 1
            sub_objs.append(f'<object id="{pid}" p:UUID="{_uuid(pid)}" '
                            f'type="model">{_mesh_xml(tm)}</object>')
            comps.append(f'<component p:path="{sub_path}" objectid="{pid}" '
                         f'p:UUID="{_uuid(1000 + pid)}" '
                         f'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
            cfg_parts.append(
                f'    <part id="{pid}" subtype="normal_part">\n'
                f'      <metadata key="name" value={quoteattr(pnom)}/>\n'
                f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                f'      <metadata key="extruder" value="{FILAMENTS[couleur]}"/>\n'
                f'      <mesh_stat edges_fixed="0" degenerate_facets="0" '
                f'facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
                f'    </part>\n')
        oid = next_id
        next_id += 1
        files[sub_path[1:]] = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" '
            f'xml:lang="en-US" {_NS}>\n'
            f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
            f' <resources>\n{"".join(sub_objs)}\n </resources>\n <build/>\n</model>\n')
        rels.append(f'<Relationship Target="{sub_path}" Id="rel-{n}" '
                    f'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
        res.append(f'  <object id="{oid}" p:UUID="{_uuid(oid)}" type="model">\n'
                   f'   <components>\n    ' + "\n    ".join(comps) +
                   '\n   </components>\n  </object>')
        tr = f"1 0 0 0 1 0 0 0 1 {px:.3f} {py:.3f} 0"
        items.append(f'  <item objectid="{oid}" p:UUID="{_uuid(2000 + oid)}" '
                     f'transform="{tr}" printable="1"/>')
        cfg_obj.append(
            f'  <object id="{oid}">\n'
            f'    <metadata key="name" value={quoteattr(nom)}/>\n'
            f'    <metadata key="extruder" value="1"/>\n' +
            "".join(f'    <metadata key="{k_}" value="{v_}"/>\n'
                    for k_, v_ in reglages.items()) + "".join(cfg_parts) +
            '  </object>\n')
        plates[plateau].append(
            '    <model_instance>\n'
            f'      <metadata key="object_id" value="{oid}"/>\n'
            '      <metadata key="instance_id" value="0"/>\n'
            f'      <metadata key="identify_id" value="{100 + oid}"/>\n'
            '    </model_instance>\n')
        assemble.append(f'   <assemble_item object_id="{oid}" instance_id="0" '
                        f'transform="{tr}" offset="0 0 0" />\n')

    files["3D/3dmodel.model"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<model unit="millimeter" xml:lang="en-US" {_NS}>\n'
        # Bambu Studio 2.x ne lit les couleurs/réglages que si la version majeure
        # du fichier est la même que la sienne (sinon : « géométrie seulement »).
        ' <metadata name="Application">BambuStudio-02.00.00.00</metadata>\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">{titre}</metadata>\n'
        ' <resources>\n' + "\n".join(res) + '\n </resources>\n'
        f' <build p:UUID="{_uuid(9999)}">\n' + "\n".join(items) +
        '\n </build>\n</model>\n')
    files["3D/_rels/3dmodel.model.rels"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns='
        '"http://schemas.openxmlformats.org/package/2006/relationships">\n ' +
        "\n ".join(rels) + '\n</Relationships>\n')
    files["_rels/.rels"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns='
        '"http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n')
    files["[Content_Types].xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns='
        '"http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType='
        '"application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType='
        '"application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    files["Metadata/model_settings.config"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(cfg_obj) +
        "".join('  <plate>\n'
                f'    <metadata key="plater_id" value="{i}"/>\n'
                f'    <metadata key="plater_name" '
                f'value={quoteattr((noms_plateaux or {}).get(i, ""))}/>\n'
                '    <metadata key="locked" value="false"/>\n' + "".join(inst) +
                '  </plate>\n' for i, inst in plates.items()) +
        '  <assemble>\n' + "".join(assemble) + '  </assemble>\n</config>\n')

    order = ["[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model",
             "3D/_rels/3dmodel.model.rels"]
    order += sorted(f for f in files if f not in order)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in order:
            z.writestr(f, files[f])


def stats_couches(zones, couche=0.2, premiere=0.2):
    """Nombre de changements de filament estimé (couleurs présentes par couche)."""
    zmax = max(m.bounding_box()[5] for m in zones.values())
    zs = np.arange(premiere / 2, zmax, couche)
    present = np.array([[not m.slice(z).is_empty() for m in zones.values()]
                        for z in zs])
    n = present.sum(axis=1)
    return int(np.maximum(n - 1, 0).sum()), len(zs)


# Réglages d'impression enregistrés dans les .3mf (objet par objet).
_QUALITE = {
    "wall_loops": "3",                 # 3 parois : surface régulière
    "sparse_infill_density": "15%",
    "sparse_infill_pattern": "gyroid",
    "seam_position": "back",           # couture au dos de la figurine
    "outer_wall_speed": "100",         # paroi extérieure plus lente = plus lisse
    "flush_into_infill": "1",          # purge en partie dans le remplissage
}
REGLAGES_CORPS = {**_QUALITE, "layer_height": "0.16", "enable_support": "0"}
REGLAGES_TETE = {**_QUALITE, "layer_height": "0.12", "enable_support": "1",
                 "support_type": "tree(auto)", "support_on_build_plate_only": "1",
                 "brim_type": "outer_only", "brim_width": "5",
                 "flush_into_support": "1"}
REGLAGES_COMPLETE = {**_QUALITE, "layer_height": "0.16", "enable_support": "1",
                     "support_type": "tree(auto)", "flush_into_support": "1"}


# -------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hauteur", type=float, default=250.0,
                    help="hauteur totale en mm (défaut 250)")
    ap.add_argument("--dossier", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()
    d_stl = os.path.join(args.dossier, "stl")
    d_col = os.path.join(args.dossier, "couleurs")
    d_col_stl = os.path.join(d_col, "stl_par_couleur")
    for d in (d_stl, d_col, d_col_stl):
        os.makedirs(d, exist_ok=True)

    elems = elements()
    fig = union(elems.values())
    k = args.hauteur / fig.bounding_box()[5]
    z_cut = Z_CUT * k

    def rapport(name, m):
        tm = to_trimesh(m)
        bb = tm.bounds
        print(f"{name}: {len(tm.faces)} tri, étanche={tm.is_watertight}, "
              f"pièces={len(m.decompose())}, {tm.volume / 1000:.1f} cm3, "
              f"{np.round(bb[1] - bb[0], 1)} mm")
        return tm

    # ---- version monochrome
    bas, haut = couper(fig, k, z_cut, peg="tenon")
    for name, m in {"souris_casse_noisette_complete.stl": fig.scale(k),
                    "souris_partie_1_corps.stl": bas,
                    "souris_partie_2_tete.stl": haut}.items():
        rapport(name, m).export(os.path.join(d_stl, name))

    # ---- version couleurs
    zones = zones_couleur(elems)
    peg_col = PALETTE["col"]
    complete, corps, tete = {}, {}, {}
    for c, m in zones.items():
        complete[c] = nettoyer(m.scale(k))
        b, h = couper(m, k, z_cut, peg="tenon" if c == peg_col else None)
        corps[c], tete[c] = nettoyer(b), nettoyer(h)

    def parties(zs, prefixe):
        out = []
        for c in FILAMENTS:
            if c in zs and not zs[c].is_empty():
                tm = rapport(f"{prefixe}_{c}", zs[c])
                tm.export(os.path.join(d_col_stl, f"{prefixe}_{c}.stl"))
                out.append((c.capitalize(), c, tm))
        return out

    p_corps, p_tete = parties(corps, "corps"), parties(tete, "tete")
    p_complete = parties(complete, "complete")
    # une pièce par fichier : sur des plateaux séparés il y a ~100
    # changements de filament de moins que les deux pièces ensemble
    corps_obj = ("Souris - corps", p_corps, 1, REGLAGES_CORPS)
    ecrire_3mf(os.path.join(d_col, "souris_couleurs_1_corps.3mf"), [corps_obj],
               "Souris casse-noisette - corps")
    ecrire_3mf(os.path.join(d_col, "souris_couleurs_2_tete.3mf"),
               [("Souris - tete", p_tete, 1, REGLAGES_TETE)],
               "Souris casse-noisette - tete")
    # les deux pièces dans un seul projet, une par plateau
    ecrire_3mf(os.path.join(d_col, "souris_couleurs_2_pieces.3mf"),
               [corps_obj, ("Souris - tete", p_tete, 2, REGLAGES_TETE)],
               "Souris casse-noisette - 2 pieces",
               noms_plateaux={1: "1 - Corps", 2: "2 - Tête"})
    ecrire_3mf(os.path.join(d_col, "souris_couleurs_complete.3mf"),
               [("Souris casse-noisette", p_complete, 1, REGLAGES_COMPLETE)],
               "Souris casse-noisette")

    for nom, zs in (("corps", corps), ("tete", tete), ("complete", complete)):
        for h in (0.2, 0.16, 0.12):
            ch, nc = stats_couches(zs, h)
            print(f"{nom} couche {h} mm : {nc} couches, ~{ch} changements de filament")
    print(f"échelle={k:.4f}, coupe à z={z_cut:.1f} mm")


if __name__ == "__main__":
    main()
