import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np, random
random.seed(5); rng=np.random.default_rng(5)
S=800; IW,IH,T=1.359,3.00,0.10
W,H=int((IW+2*T)*S),int((IH+2*T)*S)
def P(x,y): return (int(round((x+T)*S)),int(round((y+T)*S)))
def R(x0,y0,x1,y1): return [*P(x0,y0),*P(x1,y1)]
def noise(h,w,scales=((4,.5),(16,.3),(64,.2))):
    out=np.zeros((h,w),np.float32)
    for sc,wt in scales:
        a=rng.random((max(2,h//sc),max(2,w//sc))).astype(np.float32)
        out+=wt*np.asarray(Image.fromarray((a*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255
    return out-0.5
def layer(): return Image.new('RGBA',(W,H),(0,0,0,0))
img=Image.new('RGBA',(W,H),(27,30,32,255))
def comp(l):
    global img; img=Image.alpha_composite(img,l)
def shadow(shape_fn, blur=22, off=(10,14), op=140):
    m=Image.new('L',(W,H),0); shape_fn(ImageDraw.Draw(m),255)
    m=ImageChops.offset(m,*off).filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*op/255))
    l=Image.new('RGBA',(W,H),(20,16,12,0)); l.putalpha(m); comp(l)
# ---------- sol : grand carrelage effet béton gris foncé 60x60
fh,fw=int(IH*S),int(IW*S)
base=np.array([112,107,102],np.float32)
tile=int(0.6*S); fl=np.zeros((fh,fw,3),np.float32)
ox=int(0.08*S)
for r in range(-tile,fh,tile):
    for c in range(-tile,fw,tile):
        y0,y1=max(r,0),min(r+tile,fh); x0,x1=max(c+ox,0),min(c+ox+tile,fw)
        if y1<=y0 or x1<=x0: continue
        fl[y0:y1,x0:x1]=base+rng.uniform(-5,5)
n=noise(fh,fw,((3,.25),(12,.35),(50,.25),(180,.15)))
fl+=n[...,None]*38
spots=noise(fh,fw,((2,1.0),)); fl+=(spots[...,None]*10)
fl=np.clip(fl,0,255).astype(np.uint8)
fli=Image.fromarray(fl); d=ImageDraw.Draw(fli)
for r in range(-tile,fh+tile,tile):
    d.line([(0,r),(fw,r)],fill=(92,88,84),width=4)
for c in range(-tile,fw+tile,tile):
    d.line([(c+ox,0),(c+ox,fh)],fill=(92,88,84),width=4)
img.paste(fli.convert('RGBA'),P(0,0))
# éclairage : lustres en rotin (deux points chauds) + reflet doux
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
light=np.zeros((H,W),np.float32)
for lx,ly in ((IW/2,1.55),(IW/2,2.45)):
    cx,cy=P(lx,ly); light+=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*(0.75*S)**2))
light=np.clip(light,0,1)
L=Image.fromarray((light*60).astype(np.uint8)); l=Image.new('RGBA',(W,H),(255,236,205,0)); l.putalpha(L); comp(l)
# ---------- tapis de bain gris devant la douche
shadow(lambda d,f:d.rounded_rectangle(R(0.10,0.93,0.72,1.40),radius=30,fill=f),blur=8,off=(3,4),op=90)
mat=np.full((int(0.47*S),int(0.62*S),3),(150,148,146),np.float32)
mat+=noise(mat.shape[0],mat.shape[1],((1,.6),(3,.4)))[...,None]*45
mi=Image.fromarray(np.clip(mat,0,255).astype(np.uint8)); mm=Image.new('L',mi.size,0); ImageDraw.Draw(mm).rounded_rectangle([0,0,mi.width-1,mi.height-1],radius=30,fill=255)
img.paste(mi.convert('RGBA'),P(0.10,0.93),mm)
# ---------- douche : receveur blanc + paroi vitrée
shadow(lambda d,f:d.rectangle(R(0,0,IW,0.90),fill=f),blur=14,off=(0,10),op=120)
tr=np.zeros((int(0.9*S),int(IW*S),3),np.float32)+np.array([238,237,234],np.float32)
ty,tx=np.mgrid[0:tr.shape[0],0:tr.shape[1]].astype(np.float32)
edge=np.minimum.reduce([tx,ty,tr.shape[1]-tx,tr.shape[0]-ty])
tr-= (np.clip(1-edge/60,0,1)**2)[...,None]*28          # bord surélevé ombré
tr+= noise(tr.shape[0],tr.shape[1],((40,1),))[...,None]*3
img.paste(Image.fromarray(np.clip(tr,0,255).astype(np.uint8)).convert('RGBA'),P(0,0))
d=ImageDraw.Draw(img)
d.rectangle(R(0.045,0.045,IW-0.045,0.86),outline=(214,213,210),width=3)
# colonne de douche : barre chromée, mitigeur thermostatique, douchette à main + flexible
def chrome(box,r=8):
    d.rounded_rectangle(box,radius=r,fill=(178,181,186),outline=(130,133,138),width=2)
    a,b,c,e=box
    if c-a>e-b: d.line([(a+4,b+(e-b)//3),(c-4,b+(e-b)//3)],fill=(246,248,250),width=3)
    else: d.line([(a+(c-a)//3,b+4),(a+(c-a)//3,e-4)],fill=(246,248,250),width=3)
# écoulement chromé, centré sur l'axe de la douche
cx,cy=P(IW/2,0.45); d.ellipse([cx-40,cy-40,cx+40,cy+40],fill=(206,209,214),outline=(140,143,148),width=4)
d.ellipse([cx-30,cy-30,cx+30,cy+30],fill=(226,229,233)); d.arc([cx-30,cy-30,cx+30,cy+30],200,320,fill=(250,251,253),width=4)
# --- colonne de douche (mur droit, près de la vitre), d'après l'illustration
X=IW; BY=0.27                                  # position de la barre verticale
def chromebar(p0,p1,w):
    d.line([p0,p1],fill=(120,123,128),width=w+4); d.line([p0,p1],fill=(196,199,204),width=w); d.line([p0,p1],fill=(248,250,252),width=max(2,w//4))
# mitigeur thermostatique : cylindre chromé horizontal le long du mur, poignées aux deux bouts
d.rounded_rectangle(R(X-0.075,BY+0.02,X,BY+0.34),radius=8,fill=(200,203,208),outline=(120,123,128),width=2)  # tablette
d.rounded_rectangle(R(X-0.07,BY+0.025,X-0.005,BY+0.335),radius=6,fill=(226,229,233))
chromebar(P(X-0.045,BY+0.03),P(X-0.045,BY+0.33),22)
for y in (BY+0.025,BY+0.335):
    cx,cy=P(X-0.05,y); d.ellipse([cx-24,cy-18,cx+24,cy+18],fill=(186,189,194),outline=(118,121,126),width=2)
    d.line([(cx-14,cy),(cx+14,cy)],fill=(248,250,252),width=3)
# flacons posés sur le mitigeur
d.rounded_rectangle(R(X-0.090,BY+0.21,X-0.030,BY+0.265),radius=12,fill=(236,120,74),outline=(180,80,50),width=2)
d.ellipse([*P(X-0.070,BY+0.228),*P(X-0.050,BY+0.248)],fill=(250,250,250))
cx,cy=P(X-0.060,BY+0.305); d.ellipse([cx-24,cy-24,cx+24,cy+24],fill=(38,30,26),outline=(15,12,10),width=2)
d.ellipse([cx-9,cy-9,cx+9,cy+9],fill=(30,30,30)); d.line([(cx,cy),(cx-26,cy)],fill=(30,30,30),width=6)
# flexible : du dessous du mitigeur, boucle, jusqu'à la douchette
pts=[P(X-0.04-0.07*math.sin(t*math.pi*0.5), BY+0.17-0.07*t) for t in [k/30 for k in range(31)]]
d.line(pts,fill=(140,143,148),width=8); d.line(pts,fill=(214,217,221),width=3)
AY=BY+0.18   # axe de la douche (= centre du mitigeur et de l'écoulement)
# barre verticale (vue de dessus : un tube contre le mur) + support coulissant
cx,cy=P(X-0.02,AY); d.ellipse([cx-16,cy-16,cx+16,cy+16],fill=(196,199,204),outline=(120,123,128),width=2)
# douchette à main ronde, tête sombre, dans son support
chromebar(P(X-0.02,BY+0.06),P(X-0.08,BY+0.06),14)
cx,cy=P(X-0.13,BY+0.06); r=int(0.05*S)
d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(205,208,213),outline=(120,123,128),width=3)
d.ellipse([cx-r+10,cy-r+10,cx+r-10,cy+r-10],fill=(52,54,58))
for a in range(0,360,30):
    for rr in (10,22):
        x=cx+int(rr*math.cos(math.radians(a))); y=cy+int(rr*math.sin(math.radians(a))); d.ellipse([x-2,y-2,x+2,y+2],fill=(190,192,196))
# bras coudé + grand pommeau de tête carré chromé
shadow(lambda dd,f:dd.rounded_rectangle(R(X-0.47,AY-0.125,X-0.22,AY+0.125),radius=14,fill=f),blur=16,off=(14,18),op=110); d=ImageDraw.Draw(img)
chromebar(P(X-0.02,AY),P(X-0.345,AY),18)
hx0,hy0,hx1,hy1=R(X-0.47,AY-0.125,X-0.22,AY+0.125)
d.rounded_rectangle([hx0,hy0,hx1,hy1],radius=14,fill=(214,217,222),outline=(125,128,133),width=3)
hd=np.zeros((hy1-hy0,hx1-hx0,3),np.float32); gy,gx=np.mgrid[0:hd.shape[0],0:hd.shape[1]].astype(np.float32)
hd[:]=np.array([200,203,208],np.float32)+((gx-gy)/(hd.shape[0]+hd.shape[1])*70)[...,None]
hm=Image.new('L',(hx1-hx0,hy1-hy0),0); ImageDraw.Draw(hm).rounded_rectangle([0,0,hx1-hx0-1,hy1-hy0-1],radius=14,fill=255)
img.paste(Image.fromarray(np.clip(hd,0,255).astype(np.uint8)).convert('RGBA'),(hx0,hy0),hm); d=ImageDraw.Draw(img)
d.rounded_rectangle([hx0,hy0,hx1,hy1],radius=14,outline=(125,128,133),width=3)
d.line([(hx0+10,hy0+6),(hx1-10,hy0+6)],fill=(252,253,255),width=3)
cx,cy=P(X-0.345,AY); d.ellipse([cx-16,cy-16,cx+16,cy+16],fill=(180,183,188),outline=(120,123,128),width=2)
# vitre : bande verre + reflets
g=layer(); gd=ImageDraw.Draw(g)
gd.rectangle(R(0,0.885,IW,0.905),fill=(185,215,222,210))
gd.rectangle(R(0,0.84,0.55,0.885),fill=(185,215,222,70))
gd.line([P(0,0.889),P(IW,0.889)],fill=(255,255,255,200),width=3)
gd.rectangle(R(0.53,0.875,0.57,0.915),fill=(200,202,206,255))
comp(g)
# ---------- panier en rotin avec couvercle (droite, contre la douche)
cx,cy=P(IW-0.17,1.06); r=int(0.135*S)
shadow(lambda d,f:d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=f),blur=14,off=(8,12),op=150)
bk=np.zeros((2*r,2*r,3),np.float32); by,bx=np.mgrid[-r:r,-r:r].astype(np.float32)
ang=np.arctan2(by,bx); rad=np.hypot(bx,by)
weave=(np.sin(rad/3.2)*np.sin(ang*48))
bk[:]=np.array([150,98,58],np.float32); bk+=weave[...,None]*22
bk*= (1-0.35*(rad/r)**2)[...,None]
bm=Image.fromarray(((rad<r)*255).astype(np.uint8))
img.paste(Image.fromarray(np.clip(bk,0,255).astype(np.uint8)).convert('RGBA'),(cx-r,cy-r),bm)
d=ImageDraw.Draw(img); d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(110,70,40),width=5)
d.ellipse([cx-22,cy-22,cx+22,cy+22],fill=(120,78,44),outline=(95,60,32),width=4)
# ---------- meuble vasque suspendu, bois noyer, 0.50 x 0.40
vx0,vy0,vx1,vy1=IW-0.40,1.54,IW,2.04
shadow(lambda d,f:d.rectangle(R(vx0,vy0,vx1,vy1),fill=f),blur=26,off=(16,20),op=160)
a,b,c,e=R(vx0,vy0,vx1,vy1); w,h=c-a,e-b
wd=np.zeros((h,w,3),np.float32)+np.array([150,112,80],np.float32)
gy=np.arange(h,dtype=np.float32)[:,None]; gx=np.arange(w,dtype=np.float32)[None,:]
grain=np.sin(gx/3.0+6*noise(h,w,((40,1),)))*0.5+noise(h,w,((1,.5),(6,.5)))
wd+=grain[...,None]*20
wd[:, :8]*=1.4; wd[:8,:]*=1.36
img.paste(Image.fromarray(np.clip(wd,0,255).astype(np.uint8)).convert('RGBA'),(a,b))
d=ImageDraw.Draw(img); d.rectangle([a,b,c,e],outline=(105,76,52),width=4)
# vasque carrée posée (bords relevés)
cx,cy=P(IW-0.215,1.79); hw,hh=int(0.17*S),int(0.20*S)
shadow(lambda d,f:d.rounded_rectangle([cx-hw,cy-hh,cx+hw,cy+hh],radius=30,fill=f),blur=10,off=(8,10),op=130)
sk=np.zeros((2*hh,2*hw,3),np.float32)+250
sy,sx=np.mgrid[0:2*hh,0:2*hw].astype(np.float32)
dd=np.minimum.reduce([sx,sy,2*hw-sx,2*hh-sy])
bowl=np.clip(dd/55,0,1)
sk-= (bowl**1.78)[...,None]*np.array([30,28,24])     # creux ombré
sk-= (np.clip((sx-hw)/hw,0,1)*bowl)[...,None]*15
sm=Image.new('L',(2*hw,2*hh),0); ImageDraw.Draw(sm).rounded_rectangle([0,0,2*hw-1,2*hh-1],radius=30,fill=255)
img.paste(Image.fromarray(np.clip(sk,0,255).astype(np.uint8)).convert('RGBA'),(cx-hw,cy-hh),sm)
d=ImageDraw.Draw(img); d.rounded_rectangle([cx-hw,cy-hh,cx+hw,cy+hh],radius=30,outline=(226,226,228),width=4)
d.ellipse([cx-20,cy-20,cx+20,cy+20],fill=(200,202,206),outline=(150,152,156),width=4)
# robinet mural chromé
d.rounded_rectangle(R(IW-0.16,1.775,IW,1.805),radius=8,fill=(205,207,212)); d.line([P(IW-0.16,1.78),P(IW,1.78)],fill=(245,247,250),width=3)
d.ellipse([*P(IW-0.06,1.75),*P(IW-0.01,1.83)],fill=(190,192,196))
# porte-gobelet mural rouge avec brosses à dents et dentifrice (au mur, à gauche du robinet)
chrome(R(IW-0.03,1.635,IW,1.665),4)
d.rounded_rectangle(R(IW-0.10,1.61,IW-0.03,1.69),radius=14,fill=(248,248,248),outline=(200,200,202),width=3)
d.rounded_rectangle(R(IW-0.09,1.62,IW-0.04,1.68),radius=10,fill=(226,226,228))
for (x,y,c) in ((IW-0.080,1.632,(70,150,210)),(IW-0.055,1.668,(240,120,60)),(IW-0.050,1.632,(245,245,245))):
    d.ellipse([*P(x-0.012,y-0.012),*P(x+0.012,y+0.012)],fill=c,outline=(150,150,155),width=2)
d.ellipse([*P(IW-0.088,1.658),*P(IW-0.066,1.68)],fill=(250,250,250),outline=(200,60,55),width=2)
# distributeur de savon mural (blanc, pompe chromée), à droite du robinet
chrome(R(IW-0.03,1.905,IW,1.935),4)
d.rounded_rectangle(R(IW-0.10,1.88,IW-0.03,1.96),radius=16,fill=(248,248,248),outline=(200,200,202),width=3)
d.rounded_rectangle(R(IW-0.09,1.89,IW-0.04,1.95),radius=12,fill=(236,236,238))
cx,cy=P(IW-0.065,1.92); d.ellipse([cx-14,cy-14,cx+14,cy+14],fill=(190,193,198),outline=(130,133,138),width=2)
d.line([(cx,cy),(cx-34,cy)],fill=(175,178,183),width=8); d.line([(cx,cy-2),(cx-32,cy-2)],fill=(240,242,245),width=2)
# miroir LED (mince bande au mur)
d.rectangle(R(IW-0.02,1.46,IW,2.14),fill=(170,190,198)); d.line([P(IW-0.019,1.46),P(IW-0.019,2.14)],fill=(235,245,250),width=3)
# ---------- WC suspendu, abattant taupe avec pictogramme
wx=IW; wy=2.56
shadow(lambda d,f:d.ellipse(R(IW-0.55,wy-0.18,IW-0.05,wy+0.18),fill=f),blur=20,off=(14,16),op=150)
d=ImageDraw.Draw(img)
d.rounded_rectangle(R(IW-0.10,wy-0.18,IW,wy+0.18),radius=14,fill=(244,244,244),outline=(214,214,214),width=3)
d.ellipse(R(IW-0.56,wy-0.18,IW-0.06,wy+0.18),fill=(246,246,246),outline=(212,212,212),width=4)
lid=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lid)
ld.ellipse(R(IW-0.545,wy-0.165,IW-0.085,wy+0.165),fill=(96,88,92,255))
comp(lid); d=ImageDraw.Draw(img)
# reflet sur l'abattant
d=ImageDraw.Draw(img)
# pictogramme homme / femme (tourné : tête vers le mur)
def fig(cx,cy,f):
    # tête vers le mur (droite), pieds vers l'avant (gauche)
    k=0.011*S; c=(236,236,236); L=lambda a,b,e,g:d.line([(cx+int(a*k),cy+int(b*k)),(cx+int(e*k),cy+int(g*k))],fill=c,width=4)
    d.ellipse([cx+int(5.6*k),cy-int(1.7*k),cx+int(9*k),cy+int(1.7*k)],outline=c,width=4)
    if not f:
        L(5.6,0,-1.5,0); L(4.6,0,1.2,-3.2); L(4.6,0,1.2,3.2); L(-1.5,0,-6,-2); L(-1.5,0,-6,2)
    else:
        L(5.6,0,4,0); d.polygon([(cx+int(4*k),cy-int(1*k)),(cx-int(2.5*k),cy-int(3.2*k)),(cx-int(2.5*k),cy+int(3.2*k)),(cx+int(4*k),cy+int(1*k))],outline=c,width=4)
        L(3.5,-1.2,1,-3.4); L(3.5,1.2,1,3.4); L(-2.5,-1.2,-6,-1.2); L(-2.5,1.2,-6,1.2)
cx,cy=P(IW-0.31,wy)
fig(cx,cy-int(0.07*S),False); fig(cx,cy+int(0.07*S),True)
d.line([(cx-int(0.075*S),cy+int(0.012*S)),(cx+int(0.10*S),cy-int(0.012*S))],fill=(236,236,236),width=3)
# plaque de chasse
d.rectangle(R(IW-0.025,wy-0.12,IW,wy+0.12),fill=(240,240,240))
# brosse WC + spray dans le coin près de la porte
cx,cy=P(IW-0.09,IH-0.10); shadow(lambda d,f:d.ellipse([cx-45,cy-45,cx+45,cy+45],fill=f),blur=8,off=(5,6),op=120); d=ImageDraw.Draw(img)
d.ellipse([cx-45,cy-45,cx+45,cy+45],fill=(244,244,244),outline=(205,205,205),width=3); d.ellipse([cx-18,cy-18,cx+18,cy+18],fill=(70,70,72))
cx,cy=P(IW-0.20,IH-0.06); d.ellipse([cx-24,cy-24,cx+24,cy+24],fill=(210,205,120),outline=(150,145,80),width=3)
# papier toilette (mur du bas, à droite de la porte)
d.rounded_rectangle(R(IW-0.30,IH-0.11,IW-0.18,IH),radius=6,fill=(250,250,250),outline=(210,210,210),width=3)
d.rectangle(R(IW-0.31,IH-0.03,IW-0.17,IH),fill=(150,152,156))
# ---------- radiateur sèche-serviettes blanc (mur gauche, face au lavabo) + serviette
shadow(lambda d,f:d.rectangle(R(0,1.20,0.08,1.75),fill=f),blur=10,off=(8,6),op=120); d=ImageDraw.Draw(img)
d.rectangle(R(0,1.20,0.07,1.75),fill=(246,246,246),outline=(212,212,212),width=3)
for i in range(13):
    y=1.22+i*0.04; d.line([P(0.005,y),P(0.065,y)],fill=(220,220,220),width=4)
tw=np.zeros((int(0.36*S),int(0.07*S),3),np.float32)+np.array([95,88,86],np.float32)
tw+=noise(tw.shape[0],tw.shape[1],((1,1),))[...,None]*30
img.paste(Image.fromarray(np.clip(tw,0,255).astype(np.uint8)).convert('RGBA'),P(0.035,1.30))
# ---------- occlusion le long des murs
ao=Image.new('L',(W,H),0); ImageDraw.Draw(ao).rectangle(R(0,0,IW,IH),outline=255,width=26)
ao=ao.filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*0.55))
l=Image.new('RGBA',(W,H),(25,20,16,0)); l.putalpha(ao); comp(l)
# ---------- murs crème
d=ImageDraw.Draw(img); wall=(253,241,232,255)
for box in (R(-T,-T,IW+T,0),R(-T,-T,0,IH+T),R(IW,-T,IW+T,IH+T),R(-T,IH,IW+T,IH+T)): d.rectangle(box,fill=wall)
d.rectangle(R(-T,-T,IW+T,IH+T),outline=(228,214,202,255),width=3)
# porte : ouverture + seuil + chambranle bois, battant ouvert vers le couloir
dx0,dx1=0.12,IW-0.386
d.rectangle(R(dx0,IH-0.004,dx1,IH+T),fill=(112,107,102,255))
d.rectangle(R(dx0,IH+0.035,dx1,IH+0.06),fill=(176,140,104,255))
for x in (dx0-0.02,dx1): d.rectangle(R(x,IH-0.01,x+0.02,IH+T),fill=(190,150,110,255))
img=img.convert('RGB').resize((W//2,H//2),Image.LANCZOS)
img.save('/tmp/wc/wc-dessus.png')
