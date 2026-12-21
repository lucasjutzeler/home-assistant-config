"""Génère le plan 2D (SVG) et la vue 3D isométrique (SVG) de la maison."""
import math, json, sys

OUT = sys.argv[1]

# ---------- Géométrie (mètres, origine = coin nord-ouest extérieur) ----------
W, H = 20.2, 6.2

def R(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

ROOMS = [
    ("Buanderie", [(0.35,0.35),(4.4,0.35),(4.4,4.45),(2.0,4.45),(2.0,2.95),(0.35,2.95)], "#3b4656", (2.6,1.7)),
    ("Couloir", R(0.35,3.1,2.0,5.85), "#38404c", (1.15,4.9)),
    ("Escalier", R(2.05,4.55,4.4,5.85), "#2f3640", (3.2,5.2)),
    ("Bureau", [(5.225,0.35),(6.45,0.35),(6.45,3.8),(4.75,3.8),(4.75,0.78),(5.225,0.78)], "#3d4a5c", (5.85,1.9)),
    ("Chambre Nora", [(6.65,0.35),(7.6,0.35),(7.6,0.6),(9.45,0.6),(9.45,3.3),(9.0,3.8),(6.65,3.8)], "#4a4058", (8.0,2.25)),
    ("Hall", [(4.75,3.9),(9.05,3.9),(9.6,3.3),(9.6,4.3),(10.85,4.3),(10.85,5.85),(4.75,5.85)], "#38404c", (7.6,4.9)),
    ("Cuisine · Salle à manger", [(9.6,0.6),(10.45,0.6),(10.45,0.35),(13.45,0.35),(13.45,4.3),(9.6,4.3)], "#4d4636", (11.5,2.4)),
    ("Douche / WC", R(10.95,4.4,13.8,5.85), "#344a50", (12.4,5.15)),
    ("Salon", [(13.5,0.35),(19.85,0.35),(19.85,5.85),(13.9,5.85),(13.9,4.3),(13.5,4.3)], "#3a4e46", (16.8,3.1)),
    ("Terrasse", R(15.75,-1.9,18.4,0), "#4a3f35", (17.07,-0.95)),
]

WALLS = [
    # extérieurs nord (ouvertures = portes-fenêtres)
    R(0,0,1.95,0.35), R(2.85,0,6.65,0.35), R(7.6,0,10.45,0.35), R(12.4,0,16.45,0.35), R(17.85,0,20.2,0.35),
    R(7.6,0.35,10.45,0.6), R(4.65,0.35,5.225,0.78),
    # sud
    R(0,5.85,20.2,6.2),
    # ouest
    R(0,0.35,0.35,3.1), R(0,4.55,0.35,4.8),
    # est
    R(19.85,0.35,20.2,2.25), R(19.85,3.35,20.2,5.85),
    # intérieurs gauche
    R(0.35,2.95,2.05,3.1), R(1.95,3.1,2.05,3.6), R(1.95,4.45,4.4,4.55), R(1.95,4.55,2.05,5.85),
    R(4.4,0.35,4.75,4.75), R(4.4,5.6,4.75,5.85),
    # bureau / chambre
    R(4.75,3.8,5.6,3.9), R(6.45,0.35,6.65,3.9), R(7.55,3.8,9.0,3.9),
    [(9.0,3.8),(9.45,3.3),(9.6,3.3),(9.05,3.9),(9.0,3.9)],
    R(9.45,0.6,9.6,3.3),
    # WC
    R(10.85,4.3,13.9,4.4), R(10.85,4.4,10.95,4.7), R(10.85,5.5,10.95,5.85), R(13.8,4.4,13.9,5.85),
    # cuisine / salon : retour de mur et pilier
    R(13.45,0.35,13.55,0.95), R(13.45,0.95,14.0,1.45),
]
# murets de la terrasse
LOW = [R(15.75,-1.9,18.4,-1.8), R(15.75,-1.8,15.85,0), R(18.3,-1.8,18.4,0)]

# Mobilier : (pièce, polygone, hauteur réelle en m, couleur)
FURN = [  # coordonnées réelles (après mise à l'échelle)
    ("Bureau", R(6.10,0.45,6.32,1.40), 2.0, "#8a5a3a"),  # colonne de livres
    ("Bureau", R(6.47,0.53,7.25,1.51), 1.81, "#c99a5e"),  # bibliothèque
    ("Bureau", R(5.49,1.46,6.08,2.44), 0.73, "#c98d55"),  # bureau
    ("Bureau", R(5.46,2.44,6.09,2.75), 0.6, "#3f4a52"),  # caisson en verre
    ("Bureau", R(5.88,2.74,6.11,3.07), 0.6, "#e8e6e2"),  # tiroirs
    ("Bureau", R(5.49,2.75,6.00,4.31), 0.8, "#c99a5e"),  # meuble imprimante
    ("Bureau", R(7.24,3.92,7.30,4.15), 0.6, "#eeeeea"),  # radiateur
    ("Douche / WC", R(13.53,6.18,14.07,6.67), 0.85, "#9a7050"),  # meuble vasque
    ("Douche / WC", R(12.77,5.99,13.16,6.67), 0.4, "#eeeeee"),  # WC suspendu
    ("Douche / WC", R(14.44,6.30,14.73,6.63), 0.6, "#96623a"),  # panier rotin
    ("Salon", R(18.13,5.51,20.54,6.66), 0.8, "#7a3a6a"),  # canapé
    ("Salon", R(20.46,4.08,21.77,6.66), 0.8, "#8a8a8c"),  # méridienne
    ("Salon", [(20.04,1.22),(21.87,1.68),(21.71,2.33),(19.88,1.87)], 0.5, "#ecebe8"),  # meuble TV (en biais)
    ("Salon", R(18.65,4.44,20.12,5.4), 0.4, "#b07a44"),  # table basse
    ("Salon", R(15.55,1.35,16.14,2.68), 1.0, "#55595c"),  # poêle
    ("Salon", R(16.75,0.97,17.45,2.58), 0.9, "#b49a70"),  # fauteuil
    ("Chambre Nora", R(7.86,0.90,8.63,1.06), 0.55, "#aba199"),  # radiateur
    ("Chambre Nora", R(8.85,0.78,9.60,1.37), 0.55, "#a67242"),  # commode
    ("Chambre Nora", R(9.78,0.81,10.78,3.22), 0.42, "#edddd2"),  # lit
    ("Chambre Nora", R(7.62,1.46,8.15,2.84), 0.75, "#f0e0d4"),  # bureau / rangement
    ("Chambre Nora", R(7.63,2.70,7.87,3.00), 0.45, "#f0ded0"),  # tabouret
    ("Chambre Nora", R(8.39,3.71,10.32,4.32), 0.55, "#f2e2d5"),  # meuble bas
    ("Chambre Nora", R(10.43,3.53,10.57,3.67), 1.5, "#dfd5c7"),  # lampe sur pied
]
FURN_SCALE = 0.4
# Image réaliste de la chambre de Nora (vue du dessus) : pixels -> mètres (avant mise à l'échelle)
TEXTURES = {  # pièce: (image, (u0, v0, x0, y0, m/px x, m/px y))
    "Chambre Nora": ("/tmp/lampe/nora-jour.png", (854, 111, 6.65, 0.6, 2.8 / 1023, 3.2 / 1164)),
    "Bureau": ("/tmp/bureau/bureau-jour.png", (52, 53, 4.75, 0.35, 1.7 / 720, 3.45 / 1787)),
    "Salon": ("/tmp/salon/salon-room.png", (28, 17, 13.5, 0.35, 6.35 / 1274, 5.5 / 801)),
    "Douche / WC": ("/tmp/wc/wc-plan.png", (40, 40, 10.95, 4.4, 2.85 / 1200, 1.45 / 543.6)),
}

# Portes : (charnière x,y), longueur, angle de départ (deg), sens (+1/-1)
DOORS = [
    ((1.95,0.35), 0.45, 90, -1), ((2.85,0.35), 0.45, 90, 1),        # buanderie
    ((6.65,0.35), 0.48, 90, -1), ((7.6,0.35), 0.47, 90, 1),         # chambre (pf)
    ((10.45,0.35), 0.97, 90, -1), ((12.4,0.35), 0.97, 90, 1),       # cuisine (pf)
    ((16.45,0.35), 0.7, 90, -1), ((17.85,0.35), 0.7, 90, 1),        # salon -> terrasse
    ((19.85,2.25), 1.1, 180, 1),                                     # salon côté est
    ((0.35,3.1), 0.72, 0, 1), ((0.35,4.55), 0.72, 0, -1),           # couloir double
    ((0.35,5.85), 1.0, 0, -1),                                       # couloir porte
    ((2.0,3.6), 0.85, 90, 1),                                        # couloir -> buanderie
    ((6.45,3.85), 0.85, 180, 1),                                     # bureau
    ((6.65,3.85), 0.9, 0, -1),                                       # chambre
    ((4.75,5.6), 0.85, 0, -1),                                       # escalier -> hall
    ((10.9,5.5), 0.8, 180, 1),                                       # WC
]

# Éléments pilotables (position en m) : id, entité, icône, libellé
DEVICES = [
    ("abat_jour", "light.sejour_abat_jour", "mdi:lamp", "Abat-jour", (19.32, 5.45)),
    ("iris_coin", "light.sejour_iris_coin", "mdi:lightbulb", "Iris coin", (14.16, 5.04)),
    ("iris_tv", "light.sejour_iris_tv", "mdi:television-ambient-light", "Iris TV", (18.34, 0.86)),
    ("lustre", "switch.lustre", "mdi:ceiling-light", "Table", (11.5, 1.9)),
    ("spots", "switch.spots", "mdi:light-recessed", "Spots", (12.6, 3.4)),
    ("store", "cover.rfy_010203_1", "mdi:blinds", "Store", (19.6, 3.07)),
]

# ---------- Mise à l'échelle ----------
# Le croquis est à l'échelle ; le bureau mesuré fait 3,934 m de long (3,45 sur le croquis brut).
K = 3.934 / 3.45
sc = lambda poly: [(x * K, y * K) for x, y in poly]
W, H = W * K, H * K
ROOMS = [(n, sc(p), c, (lx * K, ly * K)) for n, p, c, (lx, ly) in ROOMS]
WALLS = [sc(p) for p in WALLS]
LOW = [sc(p) for p in LOW]
DOORS = [((hx * K, hy * K), L * K, a, d) for (hx, hy), L, a, d in DOORS]
DEVICES = [(a, b, c, e, (x * K, y * K)) for a, b, c, e, (x, y) in DEVICES]
TERR_Y = -1.9 * K
STAIR = (2.05 * K, 4.4 * K, 4.55 * K, 5.85 * K)

# ---------- Plan 2D ----------
def plan2d():
    S, M = 52, 40  # px par mètre, marge
    ox, oy = M, M - TERR_Y * S
    vw, vh = W * S + 2 * M, (H - TERR_Y) * S + 2 * M
    p = lambda x, y: (ox + x * S, oy + y * S)
    pts = lambda poly: " ".join("%.1f,%.1f" % p(*q) for q in poly)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw:.0f} {vh:.0f}" width="{vw:.0f}" height="{vh:.0f}" font-family="Roboto, Helvetica, Arial, sans-serif">',
         f'<rect width="100%" height="100%" fill="#1b1e20"/>']
    o.append(f'<polygon points="{pts(R(0,0,W,H))}" fill="#30363e"/>')
    for name, poly, col, _ in ROOMS:
        o.append(f'<polygon points="{pts(poly)}" fill="{col}" stroke="none"/>')
    # marches de l'escalier
    sx0, sx1, sy0, sy1 = STAIR
    for i in range(1, 12):
        x = sx0 + i * (sx1 - sx0) / 12
        o.append(f'<line x1="{p(x,sy0)[0]:.1f}" y1="{p(x,sy0)[1]:.1f}" x2="{p(x,sy1)[0]:.1f}" y2="{p(x,sy1)[1]:.1f}" stroke="#56606d" stroke-width="2"/>')
    for poly in LOW:
        o.append(f'<polygon points="{pts(poly)}" fill="#8a7a66"/>')
    for _, poly, h, col in FURN:
        o.append(f'<polygon points="{pts(poly)}" fill="{col}" fill-opacity=".35" stroke="{col}" stroke-width="1.5"/>')
    for poly in WALLS:
        o.append(f'<polygon points="{pts(poly)}" fill="#d9dde2"/>')
    for (hx, hy), L, a0, d in DOORS:
        a1 = a0 + d * 90
        x0, y0 = hx + L * math.cos(math.radians(a0)), hy + L * math.sin(math.radians(a0))
        x1, y1 = hx + L * math.cos(math.radians(a1)), hy + L * math.sin(math.radians(a1))
        sweep = 1 if d > 0 else 0
        P0, P1, PH = p(x0, y0), p(x1, y1), p(hx, hy)
        o.append(f'<path d="M{PH[0]:.1f},{PH[1]:.1f} L{P1[0]:.1f},{P1[1]:.1f} A{L*S:.1f},{L*S:.1f} 0 0 {1-sweep} {P0[0]:.1f},{P0[1]:.1f}" fill="none" stroke="#9aabb8" stroke-width="1.6" stroke-dasharray="4 3"/>')
    for name, poly, col, (lx, ly) in ROOMS:
        X, Y = p(lx, ly)
        fs = 15 if len(name) > 12 else 18
        if name in ("Douche / WC", "Escalier"): fs = 14
        o.append(f'<text x="{X:.1f}" y="{Y:.1f}" fill="#e8eaec" font-size="{fs}" text-anchor="middle" dominant-baseline="middle">{name}</text>')
    o.append('</svg>')
    return "\n".join(o)

# ---------- Vue 3D (axonométrie) ----------
TH, PH = math.radians(9), math.radians(60)
WALL_H, LOW_H, FRONT_H = 1.0, 0.35, 0.3
def proj(x, y, z):
    sx = x * math.cos(TH) - y * math.sin(TH)
    d = x * math.sin(TH) + y * math.cos(TH)
    return sx, d * math.sin(PH) - z * math.cos(PH)
def depth(x, y):
    return x * math.sin(TH) + y * math.cos(TH)
VIEW = (math.sin(TH), math.cos(TH))

def shade(hexcol, f):
    r, g, b = (int(hexcol[i:i+2], 16) for i in (1, 3, 5))
    c = lambda v: max(0, min(255, int(v * f)))
    return "#%02x%02x%02x" % (c(r), c(g), c(b))

def iso_bounds():
    xs, ys = [], []
    for x in (0, W):
        for y in (TERR_Y, H):
            for z in (0, WALL_H):
                a, b = proj(x, y, z); xs.append(a); ys.append(b)
    return min(xs), min(ys), max(xs), max(ys)

def plan3d():
    S, M = 54, 30
    x0, y0, x1, y1 = iso_bounds()
    vw, vh = (x1 - x0) * S + 2 * M, (y1 - y0) * S + 2 * M
    P = lambda x, y, z=0: ((proj(x, y, z)[0] - x0) * S + M, (proj(x, y, z)[1] - y0) * S + M)
    pts = lambda L: " ".join("%.1f,%.1f" % q for q in L)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw:.0f} {vh:.0f}" width="{vw:.0f}" height="{vh:.0f}" font-family="Roboto, Helvetica, Arial, sans-serif">',
         '<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feGaussianBlur stdDeviation="10"/></filter></defs>',
         f'<rect width="100%" height="100%" fill="#1b1e20"/>']
    # ombre portée
    o.append(f'<polygon points="{pts([P(0.2,0.3,-0.25),P(W+0.2,0.3,-0.25),P(W+0.2,H+0.3,-0.25),P(0.2,H+0.3,-0.25)])}" fill="#000" opacity=".45" filter="url(#sh)"/>')
    # dalle
    slab = [(0,0),(W,0),(W,H),(0,H)]
    o.append(f'<polygon points="{pts([P(x,y,0) for x,y in slab])}" fill="#353b43"/>')
    o.append(f'<polygon points="{pts([P(0,H,0),P(W,H,0),P(W,H,-0.18),P(0,H,-0.18)])}" fill="#15181b"/>')
    for name, poly, col, _ in ROOMS:
        o.append(f'<polygon points="{pts([P(x,y,0.001) for x,y in poly])}" fill="{shade(col,1.12)}"/>')
    # --- textures réalistes par pièce ---
    import base64
    from PIL import Image as _Img
    def tex_matrix(room, z):
        u0, v0, nx0, ny0, mx, my = TEXTURES[room][1]
        X = lambda u, v: ((nx0 + (u - u0) * mx) * K, (ny0 + (v - v0) * my) * K)
        o0 = P(*X(0, 0), z); ou = P(*X(1, 0), z); ov = P(*X(0, 1), z)
        return (ou[0]-o0[0], ou[1]-o0[1], ov[0]-o0[0], ov[1]-o0[1], o0[0], o0[1])
    defs = []
    for i_, (room, (path, _)) in enumerate(TEXTURES.items()):
        w_, h_ = _Img.open(path).size
        b64 = base64.b64encode(open(path, 'rb').read()).decode()
        mime = 'png' if path.endswith('.png') else 'jpeg'
        defs.append(f'<image id="tex{i_}" width="{w_}" height="{h_}" href="data:image/{mime};base64,{b64}"/>')
    o.append('<defs>' + ''.join(defs) + '</defs>')
    tex_id = {room: f"tex{i_}" for i_, room in enumerate(TEXTURES)}
    clip_n = [0]
    def tex_poly(room, poly, z):
        clip_n[0] += 1; cid = f"nc{clip_n[0]}"
        a = tex_matrix(room, z)
        return (f'<clipPath id="{cid}"><polygon points="{pts([P(x,y,z) for x,y in poly])}"/></clipPath>'
                f'<g clip-path="url(#{cid})"><use href="#{tex_id[room]}" transform="matrix({a[0]:.6f} {a[1]:.6f} {a[2]:.6f} {a[3]:.6f} {a[4]:.2f} {a[5]:.2f})"/></g>')
    for n_, p_, c_, _ in ROOMS:
        if n_ in TEXTURES: o.append(tex_poly(n_, p_, 0.002))
    sx0, sx1, sy0, sy1 = STAIR
    for i in range(1, 12):
        x = sx0 + i * (sx1 - sx0) / 12
        a, b = P(x, sy0, 0), P(x, sy1, 0)
        o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#5a6470" stroke-width="2"/>')
    # prismes triés de l'arrière vers l'avant
    prisms = [(poly, FRONT_H if min(y for _, y in poly) >= 5.8 else WALL_H, "#e4e7ea", False) for poly in WALLS] + [(poly, LOW_H, "#a08c74", False) for poly in LOW] + [(poly, h * FURN_SCALE, col, room if room in TEXTURES else None) for room, poly, h, col in FURN]
    def chop(t, step=0.4):
        poly, h, col, tx = t
        if len(poly) != 4 or tx: return [t]
        xs = sorted({p[0] for p in poly}); ys = sorted({p[1] for p in poly})
        if len(xs) != 2 or len(ys) != 2: return [t]
        (x0, x1), (y0, y1) = xs, ys
        out = []
        if y1 - y0 > x1 - x0:
            n = max(1, int((y1 - y0) / step))
            for i in range(n):
                out.append((R(x0, y0 + (y1-y0)*i/n, x1, y0 + (y1-y0)*(i+1)/n), h, col, tx))
        else:
            n = max(1, int((x1 - x0) / step))
            for i in range(n):
                out.append((R(x0 + (x1-x0)*i/n, y0, x0 + (x1-x0)*(i+1)/n, y1), h, col, tx))
        return out
    prisms = [q for t in prisms for q in chop(t)]
    prisms.sort(key=lambda t: max(depth(x, y) for x, y in t[0]) + 0.3 * sum(depth(x, y) for x, y in t[0]) / len(t[0]) - (4.0 if t[3] else 0))
    for poly, h, col, tx in prisms:
        n = len(poly)
        # orientation (sens horaire à l'écran car y vers le bas) -> normale sortante
        area = sum(poly[i][0]*poly[(i+1)%n][1] - poly[(i+1)%n][0]*poly[i][1] for i in range(n))
        for i in range(n):
            (ax, ay), (bx, by) = poly[i], poly[(i+1) % n]
            nx, ny = (by - ay), -(bx - ax)
            if area < 0: nx, ny = -nx, -ny
            dot = nx * VIEW[0] + ny * VIEW[1]
            if dot <= 1e-9: continue
            f = 0.62 if abs(ny) > abs(nx) else 0.78
            o.append(f'<polygon points="{pts([P(ax,ay,0),P(bx,by,0),P(bx,by,h),P(ax,ay,h)])}" fill="{shade(col,f)}" stroke="{shade(col,f)}" stroke-width=".6"/>')
        if tx:
            o.append(tex_poly(tx, poly, h))
        else:
            o.append(f'<polygon points="{pts([P(x,y,h) for x,y in poly])}" fill="{col}" stroke="{col}" stroke-width=".6"/>')
    for name, poly, col, (lx, ly) in ROOMS:
        X, Y = P(lx, ly, 0)
        if name != "Escalier":
            fs = 15 if len(name) > 12 else 17
            o.append(f'<text x="{X:.1f}" y="{Y:.1f}" fill="#cfd5db" font-size="{fs}" text-anchor="middle" opacity=".85">{name}</text>')
    o.append('</svg>')
    pos = {d[0]: {"entity": d[1], "icon": d[2], "name": d[3],
                  "left": round(100 * P(*d[4], 0)[0] / vw, 1),
                  "top": round(100 * P(*d[4], 0)[1] / vh, 1)} for d in DEVICES}
    return "\n".join(o), pos, (vw, vh)

open(f"{OUT}/plan-2d.svg", "w").write(plan2d())
svg3, pos, size = plan3d()
open(f"{OUT}/plan-3d.svg", "w").write(svg3)
json.dump({"size": size, "devices": pos}, open(f"{OUT}/positions.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(pos, ensure_ascii=False, indent=1), size)
