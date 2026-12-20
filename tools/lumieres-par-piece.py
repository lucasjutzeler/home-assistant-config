import sys, os, json
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
OUT = sys.argv[1]
sys.argv = ["gen", "/tmp/plangen_scratch"]; os.makedirs("/tmp/plangen_scratch", exist_ok=True)
G = {}; exec(open("/tmp/plangen/gen.py").read(), G)
day = Image.open("/tmp/planout/plan-3d.png").convert("RGB")
svgW, svgH = G["plan3d"]()[2]
k = day.width / svgW
S, Mg = 54, 30
x0, y0, x1, y1 = G["iso_bounds"]()
def P(x, y, z=0):
    a, b = G["proj"](x, y, z); return ((a - x0) * S + Mg) * k, ((b - y0) * S + Mg) * k
# base nuit : sombre et bleutée
night = ImageEnhance.Brightness(day).enhance(0.42)
blue = Image.new("RGB", day.size, (18, 30, 58))
night = Image.blend(night, blue, 0.28)
night.save(f"{OUT}/plan-3d-nuit.png")
rooms = {n: poly for n, poly, c, l in G["ROOMS"]}
# lumière -> pièce
LIGHTS = {"abat_jour": "Salon", "iris_coin": "Salon", "iris_tv": "Salon", "lustre": "Cuisine · Salle à manger", "spots": "Cuisine · Salle à manger"}
warm = Image.new("RGB", day.size, (255, 196, 120))
lit = ImageChops.multiply(day, Image.new("RGB", day.size, (255, 236, 205)))
lit = ImageEnhance.Brightness(lit).enhance(1.08)
devs = {d[0]: d for d in G["DEVICES"]}
small = (day.width // 4, day.height // 4)
for key, room in LIGHTS.items():
    poly = rooms[room]
    mask = Image.new("L", small, 0); d = ImageDraw.Draw(mask)
    # sol + un peu de hauteur de mur pour éclairer les murs de la pièce
    d.polygon([tuple(v / 4 for v in P(x, y, 0)) for x, y in poly], fill=255)
    d.polygon([tuple(v / 4 for v in P(x, y, 1.0)) for x, y in poly], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    # halo autour de la lampe
    lx, ly = devs[key][4]; cx, cy = P(lx, ly); cx /= 4; cy /= 4
    halo = Image.new("L", small, 0); hd = ImageDraw.Draw(halo)
    R = 110 if key != "spots" else 130
    for i in range(30, 0, -1):
        r = R * i / 30; v = int(255 * (1 - i / 30) ** 0.6)
        hd.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=max(v, 150))
    halo = halo.filter(ImageFilter.GaussianBlur(8))
    a = ImageChops.multiply(mask, halo).resize(day.size, Image.BILINEAR)
    img = Image.composite(Image.blend(lit, warm, 0.22), Image.new("RGB", day.size), a).convert("RGBA")
    img.putalpha(a)
    img.save(f"{OUT}/lumiere-{key}.png")
Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(f"{OUT}/vide.png")
# aperçu : tout allumé dans le salon + cuisine
prev = night.convert("RGBA")
for key in LIGHTS: prev.alpha_composite(Image.open(f"{OUT}/lumiere-{key}.png"))
prev.convert("RGB").save(f"{OUT}/apercu-tout-allume.png")
prev = night.convert("RGBA"); prev.alpha_composite(Image.open(f"{OUT}/lumiere-lustre.png"))
prev.convert("RGB").save(f"{OUT}/apercu-cuisine-seule.png")
print("ok", day.size)
