"""Corta las fotos de fotos/ en capas (torso, abajo, zapatos) y saca las variantes de color.

Todas las fotos comparten pose y encuadre, por eso cualquier torso calza con cualquier
pantalon. Uso: python tools/capas.py [h|m]
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

RAIZ = Path(__file__).resolve().parent.parent
FOTOS, SALE = RAIZ / 'fotos', RAIZ / 'public' / 'capas'
X0, Y0, X1, Y1 = 180, 90, 720, 1740          # recorte comun de todas las capas
H, W = 1776, 896
yy, xx = np.mgrid[0:H, 0:W]


# ---------- persona contra el fondo ----------
def alisar(a, quita, s):
    """Fondo suavizado que ignora los pixeles de `quita`."""
    w = (~quita).astype(float)
    den = nd.gaussian_filter(w, s) + 1e-6
    return np.stack([nd.gaussian_filter(a[..., c] * w, s) / den for c in range(3)], -1)


def poli(a, quita):
    x, y = xx / W * 2 - 1, yy / H * 2 - 1
    T = np.stack([x**i * y**j for i in range(4) for j in range(6) if i + j <= 5], -1)
    idx = np.flatnonzero(~quita.ravel())[::53]
    C = np.linalg.lstsq(T.reshape(-1, T.shape[-1])[idx], a.reshape(-1, 3)[idx], rcond=None)[0]
    return T @ C


def persona(ruta, seguro=None, hueco=None):
    a = np.asarray(Image.open(ruta).convert('RGB')).astype(float)
    m = np.zeros((H, W), bool)
    m[85:1725, 190:710] = True
    for it in range(3):
        B = poli(a, m)
        if it:                                  # el piso tiene una franja que el polinomio no sigue
            quita = m.copy()
            quita[1530:1725, 190:710] = True    # sin las sombras de los zapatos
            B = B + alisar(a - B, quita, 26)
        d = np.sqrt(((a - B) ** 2).sum(2))
        k = nd.gaussian_filter(d, .8) > 13
        k = nd.binary_closing(k, iterations=1)
        if seguro is not None:
            k |= seguro
        l, n = nd.label(k)
        k = l == np.argmax(nd.sum(k, l, range(1, n + 1))) + 1
        m = nd.binary_dilation(k, iterations=12)
    # tapa los huecos falsos dentro de la ropa clara; los del brazo son mas grandes o tocan el borde
    hue = nd.binary_fill_holes(k) & ~k
    l, n = nd.label(hue)
    for i, s in enumerate(nd.find_objects(l), 1):
        z = l == i
        if np.median(d[z]) > 7 or z.sum() < 40:
            k |= z
    if hueco is not None:                       # fondo que se ve entre el brazo y el torso
        k &= ~(hueco & (a.max(2) - a.min(2) < 26) & (luz(a) > 146))
        k = mayor(k, 60)
    return a, B, d, k


def cercano(a, fuente):
    """Cada pixel toma el color del pixel de `fuente` mas cercano, suavizado."""
    i = nd.distance_transform_edt(~fuente, return_distances=False, return_indices=True)
    return a[i[0], i[1]]


def calar(a, B, k):
    """Alfa segun cuanto se aleja cada pixel del fondo, y color sin restos de fondo."""
    hondo = nd.distance_transform_edt(k)
    dentro = hondo > 6
    F = cercano(a, dentro)
    F = np.where(dentro[..., None], a, nd.gaussian_filter(F, (1.2, 1.2, 0)))
    d = np.sqrt(((a - B) ** 2).sum(2))
    v = np.sqrt(((F - B) ** 2).sum(2))
    al = np.clip((d - 5) / np.maximum(v * .86 - 5, 12), 0, 1)
    al = np.maximum(al, np.clip((hondo - 2.5) / 3.5, 0, 1) * (d > np.minimum(v * .3, 22)))
    s = nd.gaussian_filter((nd.gaussian_filter(k.astype(float), 1.8) > .5).astype(float), .9)
    p = np.clip((nd.gaussian_filter(v, 3) - 34) / 34, 0, 1)
    al = np.where(dentro, 1, np.where(k, al * p + s * (1 - p), s * (1 - p) * (hondo < 1)))
    return np.where((al > .97)[..., None], a, F), al


def poligono(*ps):
    im = Image.new('L', (W, H), 0)
    for p in ps:
        ImageDraw.Draw(im).polygon(p, fill=1)
    return np.asarray(im).astype(bool)


ZAP = {
    'diario': ([(254, 1629), (256, 1619), (272, 1594), (294, 1558), (308, 1545), (340, 1545), (372, 1556), (379, 1576), (383, 1608), (383, 1615), (347, 1627), (344, 1644), (311, 1650), (283, 1650), (258, 1646)],
               [(511, 1608), (511, 1586), (515, 1565), (526, 1556), (547, 1545), (590, 1546), (597, 1556), (611, 1583), (626, 1611), (629, 1627), (627, 1644), (597, 1650), (561, 1648), (544, 1644), (540, 1627), (526, 1622), (513, 1619)]),
    'oficina': ([(317, 1512), (320, 1528), (313, 1530), (305, 1540), (295, 1563), (280, 1580), (268, 1592), (262, 1602), (262, 1615), (259, 1618), (261, 1632), (285, 1637), (310, 1636), (340, 1628), (346, 1618), (346, 1606), (360, 1604), (379, 1598), (379, 1575), (380, 1560), (376, 1540), (368, 1526), (369, 1512)],
                [(524, 1512), (526, 1528), (521, 1532), (515, 1560), (515, 1598), (535, 1605), (545, 1606), (545, 1619), (560, 1629), (600, 1637), (626, 1632), (628, 1620), (626, 1610), (622, 1595), (608, 1575), (590, 1545), (578, 1530), (577, 1512)]),
    'cena': ([(316, 1535), (311, 1538), (298, 1550), (285, 1570), (268, 1585), (256, 1600), (255, 1622), (268, 1630), (300, 1633), (330, 1628), (343, 1618), (344, 1606), (372, 1597), (374, 1585), (373, 1570), (368, 1550), (365, 1535)],
             [(525, 1535), (519, 1550), (517, 1570), (516, 1585), (518, 1598), (541, 1605), (542, 1618), (560, 1628), (600, 1633), (624, 1627), (626, 1604), (620, 1590), (605, 1570), (592, 1553), (580, 1540), (577, 1535)]),
    'noche': ([(309, 1523), (303, 1545), (290, 1565), (268, 1585), (260, 1605), (257, 1620), (270, 1632), (310, 1630), (343, 1618), (345, 1607), (360, 1602), (383, 1594), (383, 1570), (382, 1550), (378, 1528), (375, 1523)],
              [(522, 1523), (518, 1545), (516, 1565), (515, 1592), (535, 1604), (549, 1605), (549, 1620), (575, 1632), (610, 1635), (633, 1628), (635, 1615), (631, 1605), (625, 1590), (608, 1565), (598, 1545), (592, 1523)]),
    'playa': ([(325, 1505), (326, 1518), (318, 1520), (305, 1530), (293, 1545), (296, 1556), (285, 1560), (263, 1575), (260, 1590), (258, 1612), (275, 1622), (305, 1625), (335, 1620), (352, 1608), (365, 1592), (383, 1582), (383, 1555), (378, 1540), (374, 1520), (375, 1505)],
              [(513, 1505), (514, 1525), (510, 1550), (506, 1555), (505, 1580), (520, 1590), (532, 1610), (545, 1620), (575, 1627), (605, 1624), (621, 1614), (621, 1578), (607, 1562), (594, 1560), (593, 1545), (583, 1530), (566, 1520), (563, 1505)]),
    'boda': ([(303, 1520), (302, 1540), (288, 1558), (270, 1580), (262, 1600), (260, 1616), (275, 1625), (310, 1624), (345, 1612), (348, 1600), (350, 1590), (365, 1593), (384, 1586), (384, 1560), (382, 1540), (380, 1528), (375, 1522)],
             [(512, 1530), (511, 1550), (511, 1585), (530, 1594), (538, 1595), (538, 1612), (560, 1621), (600, 1625), (622, 1617), (624, 1602), (620, 1585), (605, 1560), (593, 1540), (588, 1520), (515, 1522)]),
}
# zonas claras que se confunden con el fondo: son ropa si o si
SEGURO = {
    ('h', 'diario'): poligono([(275, 406), (262, 434), (248, 470), (235, 505), (225, 537), (218, 563), (250, 574), (290, 585), (313, 588), (318, 545), (320, 440)], [(627, 406), (640, 435), (652, 475), (662, 510), (672, 545), (677, 567), (640, 576), (605, 585), (583, 590), (578, 560), (578, 420)], [(300, 400), (600, 400), (577, 600), (577, 700), (579, 740), (585, 785), (588, 854), (293, 854), (298, 800), (300, 756), (308, 735), (308, 712), (315, 681), (320, 655), (320, 600)], [(280, 1600), (320, 1555), (365, 1562), (374, 1606), (340, 1622), (336, 1638), (275, 1640)], [(520, 1600), (528, 1562), (585, 1552), (618, 1622), (620, 1640), (556, 1640), (546, 1618)]),
    ('m', 'oficina'): poligono([(330, 420), (415, 420), (449, 500), (520, 420), (600, 420), (580, 520), (560, 560), (556, 690), (330, 700)]),
    ('m', 'diario'): poligono([(284, 387), (271, 401), (263, 421), (255, 446), (246, 476), (238, 501), (234, 513), (241, 517), (263, 520), (300, 539), (318, 546), (322, 440)], [(330, 420), (590, 420), (596, 740), (398, 744), (330, 790), (332, 640)]),
    ('h', 'cena'): poligono([(274, 400), (262, 428), (250, 455), (238, 488), (225, 520), (210, 561), (240, 573), (280, 588), (309, 597), (312, 560), (312, 440)], [(626, 402), (634, 430), (646, 460), (657, 500), (667, 535), (677, 567), (650, 578), (610, 591), (586, 596), (582, 560), (580, 420)], [(290, 400), (610, 400), (580, 560), (577, 640), (577, 690), (579, 720), (583, 762), (587, 800), (592, 832), (594, 854), (289, 854), (293, 830), (298, 800), (300, 770), (303, 745), (310, 728), (310, 710), (316, 680), (317, 640), (314, 600)]),
}

HUECO = {
    ('h', 'diario'): poligono(
        [(318, 585), (312, 600), (305, 640), (304, 680), (298, 710), (290, 750), (280, 790), (272, 830), (272, 856), (290, 856), (295, 830), (297, 800), (298, 765), (299, 755), (301, 745), (306, 736), (307, 725), (307, 712), (311, 700), (314, 680), (318, 660), (319, 640), (319, 600)],
        [(579, 592), (579, 620), (578, 660), (577, 700), (578, 720), (580, 740), (583, 760), (586, 780), (587, 800), (588, 830), (591, 856), (607, 856), (607, 800), (603, 770), (595, 735), (592, 700), (588, 650), (584, 620)]),
    ('h', 'cena'): poligono(
        [(313, 603), (308, 625), (304, 650), (304, 680), (300, 710), (290, 745), (283, 775), (276, 810), (274, 856), (286, 856), (291, 830), (296, 800), (298, 770), (301, 745), (304, 735), (308, 725), (308, 710), (310, 700), (314, 680), (315, 640), (313, 620)],
        [(580, 604), (579, 640), (578, 690), (580, 720), (583, 760), (587, 800), (592, 830), (595, 856), (600, 856), (597, 840), (602, 815), (602, 790), (596, 750), (590, 700), (586, 660), (586, 630)]),
    ('m', 'diario'): poligono([(318, 584), (316, 610), (315, 640), (313, 670), (311, 700), (308, 720), (306, 745), (304, 765), (301, 790), (299, 820), (297, 850), (296, 872), (298, 890), (299, 897), (304, 882), (308, 862), (311, 842), (314, 822), (309, 812), (304, 800), (306, 788), (312, 775), (309, 763), (312, 754), (317, 745), (316, 725), (320, 700), (329, 678), (325, 650), (321, 625), (319, 600)]),
    ('m', 'oficina'): poligono(
        [(314, 720), (328, 720), (327, 738), (323, 748), (318, 765), (312, 785), (306, 805), (302, 830), (302, 850), (300, 870), (299, 900), (297, 908), (295, 900), (297, 880), (299, 855), (300, 840), (300, 825), (303, 800), (309, 782), (311, 765), (312, 740)],
        [(571, 592), (571, 600), (573, 620), (575, 645), (579, 667), (574, 660), (567, 648), (563, 638), (564, 620), (567, 600)]),
    ('m', 'cena'): poligono(
        [(313, 598), (311, 700), (305, 750), (298, 800), (294, 850), (292, 893), (297, 893), (300, 865), (304, 845), (305, 815), (314, 790), (324, 762), (333, 715), (333, 700), (324, 680), (325, 660), (318, 625), (316, 598)],
        [(562, 596), (572, 600), (576, 660), (577, 712), (584, 728), (606, 776), (600, 776), (575, 728), (567, 706), (567, 672), (560, 640), (560, 610)],
        [(626, 898), (634, 898), (636, 930), (630, 932), (627, 915)]),
}


def leer(g, n, ext):
    """Foto ya separada del fondo, con copia en .cache para no repetir el calculo."""
    c = RAIZ / '.cache' / f'{g}-{n}.npz'
    r = FOTOS / g / f'{n}.{ext}'
    if c.exists() and c.stat().st_mtime > r.stat().st_mtime:
        z = np.load(c)
        return tuple(z[i].astype(float) for i in ('a', 'col', 'al')) + (z['k'], z['B'].astype(float))
    a, B, d, k = persona(r, SEGURO.get((g, n)), HUECO.get((g, n)))
    col, al = calar(a, B, k)
    c.parent.mkdir(exist_ok=True)
    np.savez(c, a=a.astype('f4'), col=col.astype('f4'), al=al.astype('f4'), k=k, B=B.astype('f4'))
    return a, col, al, k, B


def leer_todas(g, nombres, ext):
    with ThreadPoolExecutor(4) as ex:
        return dict(zip(nombres, ex.map(lambda n: leer(g, n, ext), nombres)))


def abre(q, k):
    """La region crece hacia el fondo (nunca hacia otra prenda) para no morder el contorno."""
    return q | (nd.binary_dilation(q, iterations=4) & ~k)


def piso_gris(a, B):
    """Pixeles que son solo piso en sombra: mismo tono del fondo, mas oscuro."""
    f = luz(a) / luz(B)
    dev = np.sqrt(((a - B * f[..., None]) ** 2).sum(2))
    return (dev < 9) & (f > .5) & (f < 1.03)


def suave(m, s=.8):
    return np.clip(nd.gaussian_filter(m.astype(float), s), 0, 1)


def mayor(m, minimo=400):
    l, n = nd.label(m)
    if not n:
        return m
    t = nd.sum(m, l, range(1, n + 1))
    return np.isin(l, [i + 1 for i, v in enumerate(t) if v >= minimo])


def bajo(puntos):
    """Mascara de lo que queda por debajo de una linea quebrada (x, y)."""
    px, py = zip(*puntos)
    return yy > np.interp(xx, px, py)


def piel(a):
    r, g, b = nd.gaussian_filter(a, (1, 1, 0)).transpose(2, 0, 1)
    return (r > 1.17 * g) & (r - b > 38) & (r > 70)


def hasta_borde(z, t, n=2):
    """El contorno hereda lo que hay justo adentro, para que no quede un filo del color viejo."""
    i = nd.distance_transform_edt(~nd.binary_erosion(t, iterations=n), return_distances=False, return_indices=True)
    cerca = nd.binary_dilation(t, iterations=5)
    return z[i[0], i[1]] & cerca


# ---------- color ----------
def luz(a):
    return a @ np.array([.3, .59, .11])


def tenir(col, zona, hexa, gama=1., tope=1.9, piso=0.):
    """Cambia el color de una prenda conservando pliegues y textura."""
    t = np.array([int(hexa[i:i + 2], 16) for i in (1, 3, 5)], float)
    L = luz(col)
    ref = np.median(L[zona > .9])
    s = np.clip((L + piso) / (ref + piso), .02, 6) ** gama
    s = np.where(s > 1, 1 + (tope - 1) * np.tanh((s - 1) / max(tope - 1, .01)), s)
    s = s[..., None]
    n = np.where(s <= 1, t * s, t + (246 - t) * np.clip((s - 1) * t.mean() / (246 - t.mean()), 0, 1))
    n = n * .9 + luz(n)[..., None] * .1
    z = zona[..., None]
    return col * (1 - z) + n * z


def guardar(nombre, col, al):
    im = np.dstack([np.clip(col, 0, 255), np.clip(al, 0, 1) * 255]).round().astype('uint8')[Y0:Y1, X0:X1]
    im[im[..., 3] < 3] = 0
    f = SALE / f'{nombre}.webp'
    f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(im, 'RGBA').save(f, quality=86, alpha_quality=92, method=5, exact=False)


def sombra_borde(al, cae=11, fuerza=.34, x=(0, W), y=(0, H)):
    """Sombra corta que la prenda de arriba deja sobre la de abajo."""
    s = nd.gaussian_filter(nd.shift(al, (cae * .55, 0), order=1), cae * .45) * fuerza
    s[:, :x[0]] = 0; s[:, x[1]:] = 0; s[:y[0]] = 0; s[y[1]:] = 0
    return np.where(al > .98, 0, s)


def con_sombra(col, al, s):
    t = al + s * (1 - al)
    c = col * (al / np.maximum(t, 1e-6))[..., None]
    return c + (1 - (al / np.maximum(t, 1e-6)))[..., None] * 18, t


def unir(ca, aa, cb, ab):
    """b encima de a."""
    t = ab + aa * (1 - ab)
    c = (cb * ab[..., None] + ca * (aa * (1 - ab))[..., None]) / np.maximum(t, 1e-6)[..., None]
    return c, t


def sombra_piso(k, al_zap, desde):
    """Sombra de contacto igual para todos los zapatos."""
    z = al_zap * (yy > desde)
    a1 = nd.gaussian_filter(nd.shift(z, (5, 5), order=1), 5) * .5
    a2 = nd.gaussian_filter(nd.shift(z, (4, 20), order=1), (9, 26)) * .34
    s = np.clip(a1 + a2, 0, .55)
    s[:int(desde) - 6] = 0
    return s * np.clip((yy - desde + 6) / 40, 0, 1)


def textura(col, zona, y):
    """Relleno con la tela que hay por debajo de la fila `y`, reflejada."""
    r = np.clip(2 * y - yy, 0, H - 1)
    r = np.where(yy < y, r, yy)
    c = col[r, xx]
    ok = zona[r, xx]
    return np.where(ok[..., None], c, cercano(col, zona))


# ---------- piernas y zapatos ----------
def tramo(k, y, lado, medio):
    f = np.flatnonzero(k[y] & ((np.arange(W) < medio) if lado == 0 else (np.arange(W) >= medio)))
    return (f.min() + f.max()) / 2, f.max() - f.min() + 1


def piernas_hacia(col, al, kz, union, medio, desde, media=None):
    """Dobla las piernas descubiertas para que caigan justo en el tobillo de cada zapato."""
    c2, a2 = np.zeros_like(col), np.zeros_like(al)
    kp = al > .5
    for lado in (0, 1):
        yu = union[lado]
        cz, wz = tramo(kz, yu + 3, lado, medio)
        yl = min(yu, PIE['fin'])
        cl, wl = tramo(kp, yl, lado, medio)
        t = np.clip((yy - desde) / (yu - desde), 0, 1) ** 1.6
        dx = (cz - cl) * t
        esc = 1 + (wz / wl - 1) * t ** 3
        sy = np.where(yy > desde, desde + (yy - desde) * (yl - desde) / (yu - desde), yy)
        sx = cl + (xx - dx - cl) / esc
        zona = (xx < medio) if lado == 0 else (xx >= medio)
        zona = zona & (yy <= yu + 7)
        for c in range(3):
            c2[..., c] += np.where(zona, nd.map_coordinates(col[..., c], [sy, sx], order=1), 0)
        a2 += np.where(zona, nd.map_coordinates(al, [sy, sx], order=1), 0)
    if media:                                    # media corta blanca para los tenis
        z = suave(yy > media, 1.2)
        L = luz(c2)
        ref = np.median(L[(a2 > .9) & (yy > media)])
        blanco = np.clip(np.array([238, 238, 236.]) * (np.clip(L / ref, .4, 1.25) ** .7)[..., None], 0, 250)
        blanco *= (1 - .16 * np.exp(-((yy - media - 2) / 2.2) ** 2))[..., None]
        c2 = c2 * (1 - z[..., None]) + blanco * z[..., None]
    return c2, a2


PIE = {'fin': 1512, 'une': 0}


def zapato(nombre, col, al, kz, piso, variantes, piernas=None):
    """kz: zapato con el tobillo que se ve. Guarda el par solo y, si aplica, con piernas."""
    az = al * suave(kz)
    ap0 = az * np.clip((yy - PIE['une']) / 9, 0, 1) if piernas and PIE['une'] else az
    s = sombra_piso(kz, az, piso)
    for v, f in variantes.items():
        c = f(col) if f else col
        cs, asb = con_sombra(c, az, s * (az < .98))
        guardar(f'{nombre}-{v}', cs, asb)
        if piernas:
            cp, ap = unir(*piernas, c, ap0)
            cs, asb = con_sombra(cp, ap, s * (ap < .98))
            guardar(f'{nombre}-{v}-p', cs, asb)


def hombre():
    G = 'h'
    todo = leer_todas(G, ('diario', 'oficina', 'cena', 'noche', 'playa', 'boda'), 'jpg')
    foto = {n: v[:4] for n, v in todo.items()}
    fuera = 905
    bastas = {
        'diario': [(0, fuera), (287, fuera), (289, 856), (590, 860), (593, fuera), (W, fuera)],
        'cena': [(0, fuera), (282, fuera), (284, 859), (400, 857), (440, 856), (597, 860), (600, fuera), (W, fuera)],
        'noche': [(0, fuera), (281, fuera), (283, 838), (291, 842), (395, 835), (400, 828), (480, 828), (484, 837), (596, 844), (599, fuera), (W, fuera)],
        'playa': [(0, fuera), (284, fuera), (286, 863), (402, 857), (440, 855), (598, 863), (601, fuera), (W, fuera)],
        'boda': [(0, fuera), (284, fuera), (286, 881), (397, 881), (416, 870), (434, 844), (445, 800), (448, 756), (455, 800), (468, 837), (484, 866), (505, 881), (598, 881), (601, fuera), (W, fuera)],
    }
    lados = (xx < 305) | (xx > 568)
    abajo, torso = {}, {}
    for n, (a, col, al, k) in foto.items():
        if n == 'oficina':
            r, g, b = a.transpose(2, 0, 1)
            q = k & (yy > 730) & (luz(a) < 92) & (b > r - 4) & ~bajo([(0, 1514), (W, 1514)])
            q &= bajo([(0, 731), (312, 731), (400, 737), (426, 741), (428, 748), (472, 748), (474, 742), (585, 731), (W, 731)])
            q &= (xx > 284) & (xx < 602)
            q = mayor(nd.binary_closing(q, iterations=2), 3000)
            q = nd.binary_fill_holes(q) & k
        else:
            q = k & bajo(bastas[n])
            mano = q & lados & (yy < 1010) & piel(a)
            mano = mayor(nd.binary_closing(mano, iterations=3) & q, 250)
            mano = nd.binary_dilation(mano, iterations=1)
            q &= ~mano
        abajo[n] = q
        torso[n] = k & ~q & (yy < 1012) & (bajo([(0, 0), (W, 0)]))

    # ---- cadera completa: la foto de oficina es la unica con el pantalon hasta la cintura
    _, colN, alN, kN = foto['oficina']
    qN = abajo['oficina']
    izqN = np.array([np.flatnonzero(qN[y])[0] if qN[y].any() else 0 for y in range(H)])
    derN = np.array([np.flatnonzero(qN[y])[-1] if qN[y].any() else 0 for y in range(H)])
    hebilla = (yy < 772) & (xx > 418) & (xx < 482)
    LN = nd.gaussian_filter(luz(cercano(colN, nd.binary_erosion(qN, iterations=4) & ~hebilla & (yy > 742))), 1.6)
    refN = np.median(LN[qN & (yy > 780) & (yy < 1000)])
    forma = np.clip(LN / refN, .7, 1.22)

    corte = {'diario': 1556, 'oficina': 1514, 'cena': 1535, 'noche': 1529, 'playa': 1086, 'boda': 1533}
    pantalon = {}
    for n, (a, col, al, k) in foto.items():
        q = abajo[n].copy()
        if n == 'diario':
            q &= ~bajo([(0, 1553), (300, 1549), (340, 1547), (372, 1558), (385, 1556), (505, 1560), (515, 1560), (545, 1547), (588, 1550), (597, 1558), (W, 1558)])
            q = mayor(nd.binary_opening(q, iterations=3), 3000) | (q & (yy < 1520))
        elif n == 'boda':
            q &= ~bajo([(0, 1521), (295, 1521), (375, 1532), (510, 1532), (590, 1521), (W, 1521)])
        elif n == 'playa':
            q &= ~(piel(a) & (yy > 1040)) & (yy < 1100)
            q = mayor(nd.binary_opening(q, iterations=2), 2000)
        else:
            q &= yy < corte[n]
        if n == 'oficina':
            # huecos que tapan las manos
            izq = np.interp(np.arange(H), [840, 1005], [izqN[840], izqN[1005]])
            der = np.interp(np.arange(H), [835, 1005], [derN[835], derN[1005]])
            franja = (yy > 836) & (yy < 1006)
            lleno = franja & (xx >= izq[:, None]) & (xx <= der[:, None]) & ~q & ((xx < 330) | (xx > 540))
            roce = nd.binary_dilation(k & ~q, iterations=4) & (yy > 836) & (yy < 1010)
            c = np.where((q & ~roce)[..., None], col, cercano(col, nd.binary_erosion(q, iterations=2) & ~roce))
            t = suave(q | lleno, .7)
            A = np.where((yy > 836) & (yy < 1006) & ((xx < 330) | (xx > 540)), t, al * suave(abre(q, k), .7))
            q &= ~((yy > 836) & (yy < 1006) & ((xx < izq[:, None] - 1) | (xx > der[:, None] + 1)))
        else:
            y0 = 893 if n == 'boda' else 872 if n != 'noche' else 856
            fin = 1006
            fila = lambda y: np.flatnonzero(q[y] & (np.abs(np.arange(W) - 443) < 200))
            izq = np.interp(np.arange(H), [y0 - 6, fin], [izqN[y0 - 6] + 1, fila(fin + 10)[0] - 1])
            der = np.interp(np.arange(H), [y0 - 6, fin], [derN[y0 - 6] - 1 if derN[y0 - 6] < 603 else 597, fila(fin + 10)[-1] + 1])
            cadera = qN & (yy < y0)
            q &= ~((yy >= y0) & (yy <= fin) & ((xx < izq[:, None] - 1) | (xx > der[:, None] + 1)))
            lleno = (yy >= y0) & (yy < fin) & (xx >= izq[:, None]) & (xx <= der[:, None]) & ~q & ((xx < 340) | (xx > 530))
            real = q & (yy >= y0 - 1)
            base = np.median(col[real & (yy < 1000)], axis=0)
            limpio = nd.binary_erosion(real, iterations=3)
            suv = np.stack([nd.gaussian_filter(np.where(limpio, col[..., c], base[c]), 7) for c in range(3)], -1)
            tela = luz(col) - luz(suv)
            onda = np.abs((yy - (y0 + 8)) % 56 - 28)      # la tela se refleja en una franja corta
            r = np.clip(y0 + 8 + 28 - onda, 0, H - 1)
            tela = np.where((yy < y0 + 6) & limpio[r, xx], tela[r, xx], 0)
            sint = base * (forma ** (.8 if luz(base) < 90 else .42))[..., None] + tela[..., None] * .9
            roce = nd.binary_dilation(k & ~q, iterations=11 if n == 'playa' else 4) & (yy < fin + 4)
            c = np.where((real & ~roce)[..., None], col, cercano(col, limpio & ~roce))
            m = np.clip((y0 + 16 - yy) / 26, 0, 1)[..., None]
            c = np.where((cadera | (yy < y0 + 18))[..., None], sint * m + c * (1 - m), c)
            t = suave(real | cadera | lleno, .7)
            borde = (yy > fin) | ((np.abs(xx - 443) < 95) & (yy > y0 + 12))
            A = np.where(borde, al * suave(abre(real, k), .7), t)
        pantalon[n] = (c, A)

    # ---- torso
    def capa_torso(n):
        a, col, al, k = foto[n]
        t = torso[n]
        if n == 'oficina':
            # las presillas azules sobre la correa toman el color de la correa
            r, g, b = a.transpose(2, 0, 1)
            pres = (yy > 700) & (yy < 750) & (xx > 300) & (xx < 592) & (b > r + 6) & (luz(a) < 80)
            pres = nd.binary_dilation(pres, iterations=2) & (yy > 706) & (yy < 736)
            cu = (yy > 706) & (yy < 736) & (xx > 312) & (xx < 585) & ~pres & (luz(a) < 90)
            f = np.arange(W)
            for y in range(706, 736):
                ok = np.flatnonzero(cu[y])
                if len(ok) > 30:
                    col[y, pres[y]] = col[y, ok[np.abs(ok[None] - f[pres[y]][:, None]).argmin(1)]]
            t = t & ~((yy > 736) & (xx > 306) & (xx < 590) & (b > r + 6) & (luz(a) < 80))
        t = mayor(t, 900)
        t = nd.binary_erosion(t, iterations=1, mask=nd.binary_dilation(abajo[n], iterations=3))
        col = np.where((t & ~nd.binary_erosion(t, iterations=2) & nd.binary_dilation(abajo[n], iterations=5) & ((xx < 312) | (xx > 565)))[..., None],
                       cercano(col, nd.binary_erosion(t, iterations=3)), col)
        return col, al * suave(abre(t, k), .7), t

    manga = lambda t: t & (yy < 905)

    def ropa(n, t):
        a, col, _, _ = foto[n]
        pl = nd.binary_closing(nd.binary_opening(piel(a) & t, iterations=4), iterations=3)
        nopiel = ~nd.binary_dilation(mayor(pl, 400), iterations=2)
        if n in ('diario', 'cena'):              # tela clara con reflejo de piel: sigue siendo tela
            nopiel |= (luz(a) > 150) & (a.max(2) - a.min(2) < 48) & ((yy < 592) | ((xx > 296) & (xx < 594)))
        z = t & nopiel & (yy > 300)
        z &= ~((yy < 420) & (luz(a) < 60) & (yy < 330))
        if n == 'oficina':
            z &= (yy < 712) | (xx < 296) | (xx > 588)
            z &= ~((yy > 828) & (xx > 588))
        if n in ('diario', 'cena'):              # nada de tela por debajo de la manga
            m = {'diario': ([(217, 566), (250, 576), (290, 586), (313, 590)], [(580, 592), (620, 582), (650, 575), (679, 569)]),
                 'cena': ([(208, 563), (240, 575), (280, 590), (310, 599)], [(584, 597), (620, 588), (650, 579), (680, 569)])}[n]
            z &= ~(((bajo(m[0]) & (xx < 311)) | (bajo(m[1]) & (xx > 585))) & (yy < 604))
        if n in ('cena', 'noche'):
            z &= ~((yy > 795) & (xx > 598))
        return suave(hasta_borde(mayor(z, 300), t, 4 if n in ('diario', 'cena') else 2), .8)

    tops = {
        'diario': ('camiseta', {'blanca': None, 'negra': ('#26272b', 2.2, 2.4), 'marino': ('#27324a', 1.9, 1.8), 'terracota': ('#b4573a', 1.5, 1.4)}),
        'oficina': ('camisa', {'celeste': None, 'blanca': ('#eceef1', .8, 1.12), 'rosada': ('#e7bcc0', 1., 1.15)}),
        'cena': ('guayabera', {'blanca': None, 'celeste': ('#a8bccb', 1.2, 1.15), 'arena': ('#d3bd98', 1.2, 1.2)}),
        'noche': ('sobrecamisa', {'negra': None}),
        'playa': ('palmeras', {'verde': None, 'azul': ('#4c6780', 1., 1.6), 'coral': ('#c56a52', 1., 1.9)}),
        'boda': ('traje', {'carbon': None, 'marino': ('#26324d', .9, 1.7)}),
    }
    for n, (id_, cols) in tops.items():
        col, al, t = capa_torso(n)
        som = sombra_borde(al, 11, .3, (294, 588), ({'oficina': 730, 'noche': 826, 'boda': 874}.get(n, 852), 905))
        z = ropa(n, t)
        if n == 'boda':
            a = foto[n][0]
            sat = a.max(2) - a.min(2)
            z = suave((z > .5) & (luz(a) < 105) & (sat < 28) & ~((np.abs(xx - 452) < 34) & (yy < 575) & (sat > 22)), .8)
        if n == 'playa':                         # las hojas claras no se tiñen
            z = z * (1 - np.clip((luz(col) - 158) / 34, 0, 1) * .92)
        for v, p in cols.items():
            c = tenir(col, z, *p) if p else col
            guardar(f'{G}/{id_}-{v}', *con_sombra(c, al, som))

    # ---- abajo
    bajos = {
        'diario': ('jeans', {'azul': None, 'claro': ('#8fa6ba', .75, 1.3)}),
        'oficina': ('vestir', {'marino': None, 'arena': ('#b9a98d', .4, 1.12), 'oliva': ('#5f6349', .6, 1.4)}),
        'cena': ('lino', {'beige': None, 'blanco': ('#e9e6de', .8, 1.1), 'verde': ('#7d8a73', 1.1, 1.3)}),
        'noche': ('jeannegro', {'negro': None}),
        'playa': ('short', {'oliva': None, 'marino': ('#2f3e5a', 1.1, 1.8), 'arena': ('#c4b496', .8, 1.2)}),
        'boda': ('pantraje', {'carbon': None, 'marino': ('#26324d', .9, 1.7)}),
    }
    for n, (id_, cols) in bajos.items():
        c0, A = pantalon[n]
        for v, p in cols.items():
            c = tenir(c0, (A > .02).astype(float), *p) if p else c0
            guardar(f'{G}/{id_}-{v}', c, A)

    # ---- zapatos, solos y con las piernas del short
    a, col, al, k = foto['playa']
    kp = k & (yy > 1060) & (yy <= 1520) & ~(abajo['playa'] & ~piel(a) & (yy < 1100))
    kp = mayor(kp, 3000)
    cp = np.where((kp | (yy < 1120))[..., None], col, col)
    # la pierna sigue por debajo del short
    arriba = nd.binary_erosion(kp & (yy > 1106), iterations=2)
    pcol = np.where((yy < 1108)[..., None], cercano(col, arriba), col)
    pk = kp | ((yy > 1040) & (yy <= 1110) & kp[1112][None, :])
    piernas = (pcol, np.where(yy < 1112, suave(pk, .7), al * suave(pk, .7)))
    r, g, b = foto['diario'][0].transpose(2, 0, 1)
    linea = [(0, 1553), (300, 1549), (340, 1547), (372, 1558), (385, 1556), (505, 1560), (515, 1560), (545, 1547), (588, 1550), (597, 1558), (W, 1558)]
    pares = {   # id: (foto, donde pisa, colores, union con la pierna, alto de la media)
        'tenis': ('diario', 1585, {'blanco': None}, (1556, 1556), 1516),
        'mocasin': ('oficina', 1570, {'marron': None, 'negro': ('#1d1d20', 1., 2.2)}, (1515, 1515), None),
        'alpargata': ('cena', 1575, {'camel': None}, (1538, 1538), None),
        'botin': ('noche', 1560, {'negro': None}, None, None),
        'sandalia': ('playa', 1560, {'marron': None}, (1508, 1508), None),
        'oxford': ('boda', 1565, {'negro': None, 'marron': ('#5a3423', .6, 1.9)}, None, None),
    }
    for id_, (n, piso, cols, union, media) in pares.items():
        a, col, al, k = foto[n]
        L, sat = luz(a), a.max(2) - a.min(2)
        z = poligono(*ZAP[n])
        kz = nd.binary_erosion(z, iterations=3) | (nd.binary_dilation(z, iterations=1) & k & ~piso_gris(a, todo[n][4]))
        kz = nd.binary_fill_holes(nd.binary_opening(kz, iterations=1))
        if n == 'diario':
            kz &= bajo(linea) & ~((b > r + 14) & (yy < 1572)) & ~((yy > 1632) & (L < 168))
        al = np.where(nd.binary_erosion(z, iterations=4) & kz, 1, al)
        PIE['fin'], PIE['une'] = 1512, (union[0] - 2 if union and not media else 0)
        ps = piernas_hacia(*piernas, kz, union, 443, 1300, media) if union else None
        noskin = ~nd.binary_dilation(piel(a) & (sat > 45) & (L > 90), iterations=1)
        zz = suave(kz & noskin, .7)
        var = {v: ((lambda c, p=p: tenir(c, zz, *p)) if p else None) for v, p in cols.items()}
        zapato(f'{G}/{id_}', col, al, kz, piso, var, ps)


# ---------- mujer ----------
def curva(puntos):
    """x en funcion de y para todas las filas."""
    x, y = zip(*sorted(puntos, key=lambda p: p[1]))
    return np.interp(np.arange(H), y, x)[:, None]


def mate(a, z, r=5):
    """Alfa de una forma dibujada a mano, ajustado al borde real de la foto."""
    z = nd.gaussian_filter(z.astype(float), 1.6) > .5
    F = nd.gaussian_filter(cercano(a, nd.binary_erosion(z, iterations=r)), (1.5, 1.5, 0))
    G = nd.gaussian_filter(cercano(a, ~nd.binary_dilation(z, iterations=r)), (1.5, 1.5, 0))
    v = ((F - G) ** 2).sum(2)
    al = np.clip(((a - G) * (F - G)).sum(2) / np.maximum(v, 1), 0, 1)
    al = np.clip((al - .12) / .72, 0, 1)
    s = suave(z, 1.1)
    p = np.clip((np.sqrt(v) - 45) / 45, 0, 1)       # con poco contraste manda el dibujo
    hondo = nd.distance_transform_edt(z) - nd.distance_transform_edt(~z)
    al = np.where(hondo >= r - 1, 1, np.where(hondo <= -r + 1, 0, al * p + s * (1 - p)))
    al = np.clip(np.minimum(al, np.clip((hondo + 4) / 3, 0, 1)), 0, 1)
    al = np.maximum(al, np.clip((hondo - 1.5) / 2, 0, 1))
    return np.where((al > .97)[..., None], a, F), al


ZAPM = {
    'diario': ([(311, 1546), (311, 1575), (306, 1590), (298, 1593), (284, 1595), (268, 1600), (261, 1606), (264, 1610), (275, 1607), (283, 1608), (281, 1617), (276, 1624), (268, 1636), (262, 1643), (245, 1653), (228, 1664), (215, 1676), (211, 1684), (211, 1698), (216, 1706), (235, 1711), (262, 1712), (290, 1708), (310, 1700), (330, 1689), (350, 1682), (372, 1677), (388, 1671), (390, 1655), (388, 1640), (385, 1610), (381, 1590), (376, 1584), (370, 1587), (369, 1546)],
               [(451, 1534), (447, 1550), (440, 1565), (440, 1580), (433, 1595), (430, 1615), (428, 1630), (428, 1646), (440, 1652), (449, 1656), (450, 1672), (456, 1680), (475, 1685), (500, 1686), (525, 1684), (540, 1676), (542, 1655), (536, 1640), (520, 1620), (508, 1605), (501, 1594), (506, 1580), (519, 1591), (521, 1585), (510, 1576), (498, 1571), (497, 1534)]),
    'oficina': ([(303, 1545), (302, 1565), (298, 1590), (280, 1620), (262, 1642), (246, 1660), (225, 1680), (210, 1698), (207, 1705), (209, 1712), (222, 1715), (250, 1712), (280, 1706), (300, 1700), (308, 1690), (318, 1673), (328, 1660), (337, 1655), (338, 1668), (352, 1674), (366, 1678), (380, 1673), (386, 1671), (386, 1621), (380, 1614), (374, 1613), (372, 1600), (367, 1590), (366, 1582), (362, 1574), (361, 1545)],
                [(449, 1522), (447, 1545), (441, 1565), (436, 1575), (436, 1592), (440, 1620), (441, 1640), (442, 1668), (452, 1680), (468, 1690), (480, 1697), (492, 1692), (510, 1678), (518, 1660), (517, 1640), (511, 1615), (505, 1590), (500, 1580), (495, 1571), (496, 1560), (497, 1522)]),
    'cena': ([(298, 1500), (298, 1555), (297, 1574), (292, 1577), (292, 1585), (296, 1587), (288, 1605), (277, 1625), (262, 1645), (240, 1662), (233, 1667), (229, 1675), (229, 1690), (218, 1697), (217, 1704), (225, 1711), (245, 1716), (270, 1712), (292, 1704), (306, 1701), (313, 1694), (318, 1684), (321, 1670), (328, 1654), (331, 1650), (326, 1676), (345, 1683), (352, 1685), (374, 1680), (376, 1612), (372, 1606), (366, 1585), (362, 1575), (363, 1565), (360, 1559), (354, 1556), (354, 1500)],
             [(447, 1500), (443, 1535), (438, 1541), (435, 1546), (431, 1560), (427, 1580), (421, 1590), (418, 1590), (417, 1605), (418, 1625), (416, 1652), (425, 1656), (436, 1657), (438, 1645), (440, 1652), (439, 1665), (440, 1675), (443, 1680), (455, 1686), (478, 1690), (500, 1687), (518, 1680), (518, 1655), (512, 1645), (505, 1625), (499, 1605), (498, 1588), (500, 1586), (500, 1575), (496, 1572), (493, 1560), (494, 1545), (497, 1520), (498, 1500)]),
}


def mujer():
    G = 'm'
    foto = leer_todas(G, ('diario', 'oficina', 'cena'), 'png')
    der_pant = curva([(576, 700), (580, 706), (585, 720), (596, 745), (604, 765), (613, 790), (619, 810), (624, 840), (627, 860), (628, 905), (621, 972), (601, 1040), (589, 1100)])
    izq_pant = curva([(329, 700), (328, 738), (322, 750), (311, 785), (302, 830), (301, 850), (299, 870), (297, 905), (293, 960), (287, 1010), (281, 1068)])

    # ---- donde termina el torso y empieza lo de abajo
    abajo = {}
    a, _, _, k, _ = foto['diario']
    linea = bajo([(300, 830), (315, 820), (346, 799), (398, 749), (535, 746), (568, 764), (620, 794), (640, 800)])
    cerca = nd.binary_dilation(linea, iterations=7) & ~nd.binary_erosion(linea, iterations=7)
    oscuro = nd.gaussian_filter(luz(a), .8) < 158
    q = k & np.where(cerca, oscuro & (yy > 744), linea) & ~(piel(a) & (yy < 1085) & ((xx < 330) | (xx > 590))) & (yy < 1562)
    pie = poligono([(309, 1540), (309, 1580), (372, 1580), (372, 1540)], [(436, 1530), (436, 1580), (505, 1580), (505, 1530)])
    q &= ~(pie & bajo([(280, 1552), (305, 1555), (340, 1556), (365, 1554), (392, 1548), (430, 1538), (460, 1540), (490, 1541), (520, 1540), (536, 1532)]))
    q &= ~bajo([(280, 1546), (290, 1553), (330, 1557), (372, 1555), (392, 1541), (400, 1540), (430, 1528), (450, 1538), (490, 1543), (530, 1539), (540, 1528)])
    abajo['diario'] = nd.binary_fill_holes(mayor(nd.binary_opening(q, iterations=1), 3000)) & k

    a, _, _, k, _ = foto['oficina']
    q = k & (yy > 704) & (luz(a) < 80) & (a[..., 0] - a[..., 2] < 26) & (xx >= izq_pant - 3) & (xx <= der_pant + 1) | \
        (k & (yy > 1068) & (yy < 1500))
    mano = nd.binary_dilation(mayor(nd.binary_closing(piel(a) & k & (yy > 895) & (yy < 1080), iterations=2), 200), iterations=1)
    q |= k & (yy > 930) & (yy < 1070) & ~mano & (xx > 292) & (xx <= der_pant)
    q |= nd.binary_dilation(q, iterations=2) & k & (yy < 905) & (xx < 340) & (xx >= izq_pant)
    q &= bajo([(300, 719), (330, 719), (372, 722), (440, 717), (470, 716), (500, 711), (540, 710), (560, 708), (576, 704), (640, 700)])
    q &= ~bajo([(270, 1532), (283, 1540), (302, 1548), (360, 1544), (374, 1541), (400, 1541), (440, 1520), (482, 1530), (500, 1529), (534, 1521)])
    q &= ~(pie & piel(a) & (yy > 1500))
    q &= ~((yy > 770) & (yy < 905) & (xx < izq_pant))
    abajo['oficina'] = nd.binary_fill_holes(mayor(nd.binary_opening(q, iterations=1), 3000)) & k

    a, _, _, k, _ = foto['cena']
    brazos = poligono([(200, 600), (315, 600), (314, 690), (306, 745), (299, 795), (295, 840), (293, 892), (299, 905), (304, 920), (307, 940), (308, 960), (306, 985), (302, 1000), (299, 1018), (293, 1022), (293, 1040), (290, 1058), (284, 1062), (281, 1074), (200, 1080)],
                      [(577, 690), (579, 722), (592, 750), (604, 776), (612, 803), (620, 837), (627, 875), (630, 900), (633, 925), (626, 940), (622, 960), (620, 978), (618, 995), (615, 1010), (611, 1024), (607, 1034), (602, 1039), (605, 1046), (607, 1052), (622, 1060), (700, 1060), (700, 690)])
    corte_top = bajo([(300, 711), (331, 711), (360, 715), (400, 717), (440, 716), (500, 714), (540, 711), (560, 708), (573, 704), (600, 700)])
    basta = [(250, 1334), (257, 1336), (280, 1339), (320, 1341), (345, 1343), (375, 1348), (400, 1350), (440, 1351), (470, 1350), (500, 1347), (520, 1342), (550, 1336), (575, 1330), (600, 1323), (622, 1315), (632, 1306)]
    abajo['cena'] = mayor(k & corte_top & ~brazos & ~bajo(basta), 3000)

    # ---- prendas de abajo, completas por detras de las manos
    lados = {
        'oficina': (izq_pant, der_pant, (836, 1070), (850, 975)),
        'diario': (curva([(299, 893), (292, 960), (285, 1020), (277, 1072)]), None, (893, 1074), None),
        'cena': (curva([(294, 890), (290, 960), (286, 1020), (283, 1072)]),
                 curva([(580, 712), (586, 728), (599, 752), (609, 775), (617, 800), (625, 835), (631, 870), (634, 900), (630, 925), (626, 950), (621, 985), (609, 1030), (603, 1060)]), (888, 1076), (715, 970)),
    }
    prenda = {}
    for n in foto:
        a, col, al, k, B = foto[n]
        q = abajo[n]
        iz, de, fi, fd = lados[n]
        lleno = np.zeros_like(q)
        if iz is not None:
            lleno |= (yy >= fi[0]) & (yy <= fi[1]) & (xx >= iz) & (xx < 345)
        if de is not None:
            lleno |= (yy >= fd[0]) & (yy <= fd[1]) & (xx <= de) & (xx > 545)
        lleno &= ~q
        l, m = nd.label(lleno)                   # solo lo que toca la prenda
        toca = np.unique(l[nd.binary_dilation(q, iterations=3) & lleno])
        lleno = np.isin(l, toca[toca > 0])
        if n != 'diario':                        # un poco mas de tela por debajo del torso
            fila = np.flatnonzero(q[724])
            lleno |= (yy > 700) & (yy < 726) & (xx >= fila[0]) & (xx <= fila[-1]) & ~q
        roce = nd.binary_dilation(k & ~q, iterations=4) & (yy < 1090)
        limpio = q & ~roce
        c = cercano(col, limpio)
        c = np.where((limpio)[..., None], col, nd.gaussian_filter(c, (2.2, 1.2, 0)))
        S = suave(abre(q, k) | lleno, .7)
        i = nd.distance_transform_edt(~(q | lleno), return_distances=False, return_indices=True)
        prenda[n] = (c, S * np.where(lleno[i[0], i[1]], 1, al), q | lleno)

    # ---- los jeans quedan con la pretina a la vista cuando la blusa va por dentro
    col, A, q = prenda['diario']
    tela = q & ~nd.binary_dilation(~q, iterations=3)
    base = np.stack([nd.gaussian_filter(cercano(col, tela)[..., c], 7) for c in range(3)], -1)
    grano = np.stack([nd.gaussian_filter(np.where(tela, col[..., c], base[..., c]), 7) for c in range(3)], -1)
    r = np.clip(2 * 838 - yy, 0, H - 1)
    relleno = base * .93 + (col - grano)[r, xx] * tela[r, xx][..., None]
    m = suave(tela & (yy > 740), 1.2)[..., None]
    c = col * m + relleno * (1 - m)
    sube = np.interp(np.arange(W), [320, 400, 455, 535, 590], [9, 1, 0, 5, 17])[None, :]
    ancho = 46                                   # la pretina se repite desde el tramo que si se ve
    u = np.abs((xx - 404) % (2 * ancho) - ancho)
    u = 404 + ancho - u
    ys = np.clip(yy + sube, 0, H - 1)
    banda = np.stack([nd.map_coordinates(col[..., i], [ys, u], order=1) for i in range(3)], -1)
    en = np.clip((779 - ys) / 3, 0, 1) * np.clip((ys - 738) / 3, 0, 1)
    en = en * np.maximum(np.clip((402 - xx) / 4, 0, 1), np.clip((xx - 528) / 6, 0, 1))
    en = en * np.where((xx > 384) & (xx < 402), np.clip((390 - xx) / 5, 0, 1), 1)
    c = c * (1 - en[..., None]) + banda * en[..., None]
    zs = 757 + (yy - 716) * (980 - 757) / (980 - 716)       # sube la pretina hasta la cintura
    ys = np.where(yy < 980, zs, yy)
    c = np.stack([nd.map_coordinates(c[..., i], [ys, xx], order=1) for i in range(3)], -1)
    A2 = nd.map_coordinates(A, [ys, xx], order=1)
    iz = curva([(331, 700), (330, 725), (326, 750), (320, 780), (315, 805), (312, 830), (308, 860)])
    de = curva([(576, 700), (582, 718), (592, 742), (602, 765), (612, 790), (619, 815), (624, 840), (626, 860)])
    sil = suave((xx >= iz) & (xx <= de), .7)
    w = np.clip((yy - 832) / 16, 0, 1)
    A2 = np.where(yy < 850, sil * (1 - w) + A2 * w, A2) * (yy > 703)
    borde = np.clip(np.minimum(xx - iz, de - xx) / 26, 0, 1)
    c = c * np.where(yy < 850, .74 + .26 * borde * (1 - w) + .26 * w, 1)[..., None]
    prenda['jeans'] = (c, A2, A2 > .5)

    bajos = {
        'jeans': ('jeans', {'azul': None, 'claro': ('#93adc3', .42, 1.18), 'crudo': ('#ddd6c8', .2, 1.08)}),
        'oficina': ('pantalon', {'negro': None, 'arena': ('#c3b196', .3, 1.12), 'marino': ('#2b3650', .5, 1.7)}),
        'cena': ('falda', {'champan': None, 'esmeralda': ('#1f5a48', 1.25, 2.3), 'negra': ('#222226', 1.7, 3.4)}),
    }
    for n, (id_, cols) in bajos.items():
        c0, A, _ = prenda[n]
        for v, p in cols.items():
            c = tenir(c0, (A > .02).astype(float), *p) if p else c0
            guardar(f'{G}/{id_}-{v}', c, A)

    # ---- torsos
    cuello = poligono([(380, 330), (391, 350), (397, 370), (408, 383), (421, 392), (419, 410), (424, 425), (436, 460), (449, 495), (470, 468), (501, 430), (504, 421), (498, 404), (510, 399), (525, 386), (532, 375), (531, 362), (520, 330)])
    tops = {
        'diario': ('camiseta', {'blanca': None, 'negra': ('#26272b', 2.2, 2.4), 'coral': ('#d0634c', 1.5, 1.3)}),
        'oficina': ('blusa', {'marfil': None, 'esmeralda': ('#1f6350', 1.3, 2.2), 'vino': ('#6d2236', 1.3, 2.2)}),
        'cena': ('top', {'negro': None, 'blanco': ('#e4e2dd', .16, 1.08)}),
    }
    for n, (id_, cols) in tops.items():
        a, col, al, k, B = foto[n]
        L, sat = luz(a), a.max(2) - a.min(2)
        t = k & ~abajo[n] & (yy < 1080)
        if n == 'oficina':                       # restos del pantalon negro entre el puño y la cadera
            t &= ~((L < 80) & (yy > 735) & (yy < 916) & (xx > 286) & (xx < 320))
        t = mayor(t, 700)
        roza = nd.binary_dilation(abajo[n], iterations=3)
        t = nd.binary_erosion(t, iterations=1, mask=roza)
        col = np.where((t & ~nd.binary_erosion(t, iterations=2) & nd.binary_dilation(abajo[n], iterations=5))[..., None],
                       cercano(col, nd.binary_erosion(t, iterations=3)), col)
        pelo = (L < 95) & (yy < 398) & ((xx < 398) | (xx > 503))
        if n == 'diario':
            z = t & (yy > 348) & ~pelo & ~nd.binary_dilation(mayor(nd.binary_opening(piel(a), iterations=3), 400), iterations=1)
            z &= ~((yy > 556) & (xx < 300)) & ~((yy > 590) & (xx > 618))
        elif n == 'oficina':
            z = t & (yy > 345) & ~pelo & ~cuello
            z &= ~(bajo([(230, 915), (246, 912), (262, 900), (281, 891), (293, 896), (300, 903)]) & (xx < 400))
            z &= ~(bajo([(620, 922), (628, 921), (640, 915), (655, 914), (668, 921), (690, 924)]) & (xx > 500))
        else:
            z = t & (L < 70) & (a[..., 0] - a[..., 2] < 24) & (xx > 305) & (xx < 594)
            z &= bajo([(300, 377), (357, 377), (400, 400), (540, 400), (556, 381), (573, 383), (588, 390)])
            z = nd.binary_closing(z, iterations=2) & t
        z = nd.binary_opening(mayor(z, 300), iterations=1)
        if n == 'cena':
            z = nd.gaussian_filter(z.astype(float), 2.2) > .47
            z |= nd.binary_dilation(z, iterations=2) & (L < 52) & t
            z |= nd.binary_dilation(z, iterations=8) & t & (L < 70) & (a[..., 0] - a[..., 2] < 20) & (yy > 440)
        else:
            z |= nd.binary_dilation(z, iterations=6) & t & (L > 150) & (sat < 62) & (yy > 345)
            z |= nd.binary_dilation(z, iterations=1) & t & (yy > 380)
        z = suave(hasta_borde(z, t, 4 if n == 'diario' else 2) & (~pelo | (n == 'cena')), .8)
        som = sombra_borde(al * t, 9, .3, (320, 600), (712 if n != 'diario' else 740, 760 if n != 'diario' else 845))
        A = al * suave(abre(t, k), .7)
        for v, p in cols.items():
            c = tenir(col, z, *p) if p else col
            guardar(f'{G}/{id_}-{v}', *con_sombra(c, A, som))

    # ---- piernas y zapatos
    a, col, al, k, B = foto['cena']
    kp = mayor(k & bajo(basta) & (yy <= 1550) & ~nd.binary_dilation(abajo['cena'], iterations=1), 2000)
    arriba = nd.binary_erosion(kp & (yy > 1356), iterations=2)
    pcol = np.where((yy < 1358)[..., None], cercano(col, arriba), col)
    pk = kp | ((yy > 1290) & (yy <= 1360) & kp[1362][None, :])
    piernas = (pcol, np.where(yy < 1362, suave(pk, .7), al * suave(pk, .7)))
    PIE['fin'] = 1522
    pares = {
        'tenis': ('diario', (1612, 1592), {'blanco': None}),
        'slingback': ('oficina', (1552, 1538), {'negro': None, 'nude': ('#c39b80', .2, 1.16)}),
        'sandalia': ('cena', (1520, 1512), {'dorada': None, 'plateada': ('#b9bcc2', 1., 1.35)}),
    }
    for id_, (n, union, cols) in pares.items():
        a = foto[n][0]
        z = poligono(*ZAPM[n])
        c0, az = mate(a, z)
        tobillo = poligono([(311, 1500), (311, 1640), (369, 1640), (369, 1500)], [(447, 1500), (447, 1640), (497, 1640), (497, 1500)])
        pc, pa = piernas_hacia(*piernas, tobillo if n == 'diario' else z, union, 403, 1345)
        carne = nd.binary_erosion(piel(a) & z, iterations=2)
        if n == 'diario':
            hueco = nd.binary_dilation(carne, iterations=3) & (yy < 1625) & (a.max(2) - a.min(2) > 26)
            hueco = nd.binary_fill_holes(nd.binary_closing(hueco | (z & (yy < 1574) & (luz(a) < 150)), iterations=2))
            az = az * (1 - suave(hueco, .9))
            az[:1577, :403] = 0; az[:1558, 403:] = 0; az[:1580, 403:451] = 0
            sombra = nd.gaussian_filter(az, 5)[..., None]
            pc = pc * (1 - .5 * np.clip(sombra, 0, .5))
        else:
            for lado, yu in enumerate(union):    # misma luz en la pierna y en el tobillo
                zona = (xx < 403) if lado == 0 else (xx >= 403)
                pier = np.median(pc[zona & (pa > .95) & (yy > yu - 16) & (yy < yu - 3)], axis=0)
                tob = carne & zona & (yy > yu + 5) & (yy < yu + 22)
                g = np.clip(np.median(c0[tob], axis=0) / pier, .75, 1.3)
                pc = pc * (1 + (g - 1) * (np.clip((yy - 1400) / (yu - 1400), 0, 1) * zona)[..., None])
        une = np.where(xx < 403, union[0], union[1])
        if n != 'diario':
            az = az * np.clip((yy - une + 2) / 9, 0, 1)
        kz = az > .5
        L, sat = luz(a), a.max(2) - a.min(2)
        if n == 'cena':                          # solo el metal, no la piel
            r, g, b = nd.gaussian_filter(a, (.7, .7, 0)).transpose(2, 0, 1)
            zz = kz & (yy > 1545) & ((g - b) > .47 * (r - b) + 2) & (r - b > 20)
            zz = nd.binary_closing(zz, iterations=2)
        else:
            zz = kz & ~nd.binary_dilation(mayor(nd.binary_opening(piel(a) & z & (L > 62)), 120), iterations=1)
        zz = mayor(zz, 60)
        zz = suave(zz | (hasta_borde(zz, kz) & ~carne), .7)
        s = sombra_piso(kz, az, 1636)
        for v, p in cols.items():
            c = tenir(c0, zz, *p) if p else c0
            for suf, corta in (('', 1480), ('-p', 0)):
                cp, ap = unir(pc, pa * np.clip((yy - corta) / 5, 0, 1), c, az)
                guardar(f'{G}/{id_}-{v}{suf}', *con_sombra(cp, ap, s * (ap < .98)))


if __name__ == '__main__':
    que = sys.argv[1:] or ['h', 'm']
    if 'h' in que:
        hombre()
    if 'm' in que:
        mujer()
