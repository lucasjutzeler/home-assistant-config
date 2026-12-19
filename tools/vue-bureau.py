import math, sys, os
OUTDIR = sys.argv[1]
sys.argv = ["gen", "/tmp/plangen_scratch"]; os.makedirs("/tmp/plangen_scratch", exist_ok=True)
G = {}; exec(open("/tmp/plangen/gen.py").read(), G)
R, shade = G["R"], G["shade"]
K = 3.934 / 3.45
X0, X1, Y0, Y1 = 4.4*K, 6.65*K, 0.0, 3.9*K
def inside(poly):
    cx = sum(p[0] for p in poly)/len(poly); cy = sum(p[1] for p in poly)/len(poly)
    return X0-0.01 <= cx <= X1+0.01 and Y0-0.01 <= cy <= Y1+0.01
def clip(poly):
    return [(min(max(x,X0),X1), min(max(y,Y0),Y1)) for x,y in poly]
walls = [clip(p) for p in G["WALLS"] if inside(clip(p)) and len({q for q in clip(p)})>2]
# murs bas devant (sud) et à droite (est) pour voir dedans
LABELS = {0:"Étagère classeurs",1:"Livres",2:"Bureau",3:"Armoire",4:"Imprimante",5:"Radiateur"}
furn = [(p,h,c) for (room,p,h,c) in G["FURN"] if room=="Bureau"]
TH, PH = math.radians(32), math.radians(45)
VIEW = (math.sin(TH), math.cos(TH))
def proj(x,y,z):
    sx = x*math.cos(TH) - y*math.sin(TH); d = x*math.sin(TH)+y*math.cos(TH)
    return sx, d*math.sin(PH) - z*math.cos(PH)
depth = lambda x,y: x*math.sin(TH)+y*math.cos(TH)
prisms=[]
for p in walls:
    ys=[q[1] for q in p]; xs=[q[0] for q in p]
    low = min(ys) >= 3.75*K or (min(xs) >= 6.4*K)
    prisms.append((p, 0.25 if low else 2.4, "#e4e7ea"))
prisms += [(p,h,c) for p,h,c in furn]
# horloge (sur la face sud du pilier) et velux (dessin au sol)
S=150; M=60
pts3=[proj(x,y,z) for p,h,_ in prisms for (x,y) in p for z in (0,h)]
mnx=min(a for a,b in pts3); mny=min(b for a,b in pts3); mxx=max(a for a,b in pts3); mxy=max(b for a,b in pts3)
vw,vh=(mxx-mnx)*S+2*M,(mxy-mny)*S+2*M+40
P=lambda x,y,z=0: ((proj(x,y,z)[0]-mnx)*S+M,(proj(x,y,z)[1]-mny)*S+M)
pts=lambda L:" ".join("%.1f,%.1f"%q for q in L)
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw:.0f} {vh:.0f}" width="{vw:.0f}" height="{vh:.0f}" font-family="Roboto, Helvetica, Arial, sans-serif">',
   '<rect width="100%" height="100%" fill="#1b1e20"/>']
floor=[(X0,0),(X1,0),(X1,Y1),(X0,Y1)]
o.append(f'<polygon points="{pts([P(x,y) for x,y in floor])}" fill="#353b43"/>')
o.append(f'<polygon points="{pts([P(x,y) for x,y in G["ROOMS"][3][1]])}" fill="#b9ad98"/>')  # parquet clair
for i in range(1,14):
    y=0.40+i*0.3
    if y>4.3: break
    x0=5.415 if y>0.89 else 5.96
    a,b=P(x0,y),P(7.353,y); o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#a89c86" stroke-width="1.5"/>')
# chop + tri
def chop(t,step=0.25):
    poly,h,col=t
    xs=sorted({p[0] for p in poly}); ys=sorted({p[1] for p in poly})
    if len(poly)!=4 or len(xs)!=2 or len(ys)!=2: return [t]
    (x0,x1),(y0,y1)=xs,ys; out=[]
    if y1-y0>x1-x0:
        n=max(1,int((y1-y0)/step)); out=[(R(x0,y0+(y1-y0)*i/n,x1,y0+(y1-y0)*(i+1)/n),h,col) for i in range(n)]
    else:
        n=max(1,int((x1-x0)/step)); out=[(R(x0+(x1-x0)*i/n,y0,x0+(x1-x0)*(i+1)/n,y1),h,col) for i in range(n)]
    return out
ps=[q for t in prisms for q in chop(t)]
ps.sort(key=lambda t: max(depth(x,y) for x,y in t[0])+0.3*sum(depth(x,y) for x,y in t[0])/len(t[0]))
for poly,h,col in ps:
    n=len(poly); area=sum(poly[i][0]*poly[(i+1)%n][1]-poly[(i+1)%n][0]*poly[i][1] for i in range(n))
    for i in range(n):
        (ax,ay),(bx,by)=poly[i],poly[(i+1)%n]; nx,ny=(by-ay),-(bx-ax)
        if area<0: nx,ny=-nx,-ny
        if nx*VIEW[0]+ny*VIEW[1]<=1e-9: continue
        f=0.66 if abs(ny)>abs(nx) else 0.8; c=shade(col,f)
        o.append(f'<polygon points="{pts([P(ax,ay,0),P(bx,by,0),P(bx,by,h),P(ax,ay,h)])}" fill="{c}" stroke="{c}" stroke-width=".8"/>')
    o.append(f'<polygon points="{pts([P(x,y,h) for x,y in poly])}" fill="{col}" stroke="{col}" stroke-width=".8"/>')
# horloge sur la face sud du pilier (y=0.85, x 4.75-5.4)
cx,cy=P(5.69,0.89,1.7); o.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="26" ry="24" fill="none" stroke="#222" stroke-width="4"/>')
# écrans sur le bureau
for y in (1.2,1.7):
    o.append(f'<polygon points="{pts([P(5.5,y,0.78),P(5.5,y+0.45,0.78),P(5.5,y+0.45,1.13),P(5.5,y,1.13)])}" fill="#16191c"/>')
# étiquettes
lab=[("Bibliothèque",(6.95,0.58,1.814)),("Bureau",(5.72,1.65,0.73)),("Rangement",(5.64,2.7,1.0)),("Imprimante",(5.64,3.4,0.8)),("Radiateur",(7.3,3.7,0.6)),("Porte",(6.9,4.45,0.0))]
for t,(x,y,z) in lab:
    a,b=P(x,y,z); o.append(f'<text x="{a:.1f}" y="{b-10:.1f}" fill="#fff" font-size="22" text-anchor="middle" stroke="#1b1e20" stroke-width="5" paint-order="stroke">{t}</text>')
o.append(f'<text x="{vw/2:.0f}" y="{vh-22:.0f}" fill="#cfd5db" font-size="26" text-anchor="middle">Bureau · 1,91 × 3,93 m · vue depuis la porte</text>')
o.append('</svg>')
open(f"{OUTDIR}/bureau-3d.svg","w").write("\n".join(o))
