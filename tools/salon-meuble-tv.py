from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np
im=Image.open('/tmp/salon/salon-room-v3.png').convert('RGB')
W,H=im.size; o=np.asarray(im).astype(np.float32)
wall=o[100:140,830:860].reshape(-1,3).mean(0)
# --- masque du meuble TV
mask=Image.new('L',(W,H),0); d=ImageDraw.Draw(mask)
d.rectangle([819,121,1149,211],fill=255); d.rectangle([869,69,1112,163],fill=255)
m=np.asarray(mask).copy()
reg=o[92:156,1100:1158]; m[92:156,1100:1158]|=((np.abs(reg-wall).sum(-1)>40)*255).astype(np.uint8)
mask=Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
unit=im.convert('RGBA')
# façade redessinée d'après la photo (dessin x4 puis réduit pour des bords doux)
F=4; fx0,fy0,fx1,fy1=818,172,1152,213
fw,fh=(fx1-fx0)*F,(fy1-fy0)*F
fp=Image.new('RGBA',(fw,fh),(0,0,0,0)); fd=ImageDraw.Draw(fp)
P=lambda x,y:((x-fx0)*F,(y-fy0)*F)
def RR(x0,y0,x1,y1,**k): fd.rounded_rectangle([*P(x0,y0),*P(x1,y1)],**k)
RR(822,174,1149,180,radius=4,fill=(238,236,232,255))                      # chant du plateau
fd.line([P(822,180),P(1149,180)],fill=(196,192,186,255),width=3)
RR(828,181,899,209,radius=26,fill=(244,243,240,255))                      # cube arrondi
RR(831,183.5,896,206.5,radius=18,fill=(92,84,78,255))
RR(902,181,1146,209,radius=6,fill=(244,243,240,255))                     # caisson ouvert
RR(905,183.5,1143,206.5,radius=3,fill=(86,79,74,255))
# dégradé d'ombre dans les ouvertures
for k_ in range(12):
    fd.line([P(905,183.6+k_*0.15),P(1143,183.6+k_*0.15)],fill=(60,55,52,90),width=1)
fd.line([P(905,194.2),P(1143,194.2)],fill=(186,198,204,230),width=6)       # étagère en verre
fd.ellipse([*P(857,190),*P(869,204)],fill=(118,138,148,255))              # vase
fd.ellipse([*P(859,187),*P(867,192)],fill=(250,250,244,255))
fd.ellipse([*P(838,197),*P(847,204)],fill=(40,40,42,255)); fd.ellipse([*P(879,197),*P(888,204)],fill=(40,40,42,255))
RR(960,188,985,193.5,radius=4,fill=(236,236,233,255)); RR(1005,189,1022,193.5,radius=4,fill=(230,230,228,255))
RR(968,197,990,205.5,radius=4,fill=(240,240,238,255)); fd.ellipse([*P(977.5,203),*P(980.5,205)],fill=(80,140,255,255))
RR(941,186,946,205.5,radius=8,fill=(214,214,214,255))
RR(1098,198,1134,205.5,radius=3,fill=(30,30,33,255)); RR(1102,194.5,1130,198.5,radius=3,fill=(44,44,48,255))
fp=fp.resize((fx1-fx0,fy1-fy0),Image.LANCZOS)
ua=np.asarray(unit).copy(); ua[fy0:fy1,fx0:fx1,3]=0
unit=Image.fromarray(ua,'RGBA'); unit.alpha_composite(fp,(fx0,fy0))
m=np.asarray(mask).copy(); m[fy0:fy1,fx0:fx1]=np.asarray(fp)[...,3]
unit.putalpha(Image.fromarray(m))
# --- fond propre : mur (dégradé par rangée) + parquet recopié
a=o.copy(); x0,x1=792,1237
for y in range(16,150):
    L=o[y,x0-4:x0].mean(0); R=o[y,1236:1238].mean(0) if False else o[y,x0-4:x0].mean(0)
    a[y,x0:x1]=L
a[16:150,x0:x1]+=np.random.default_rng(1).normal(0,1.2,(134,x1-x0,1))
a[150:240,x0:x1]=o[150+90:240+90,x0:x1]
fm=np.zeros((H,W),np.float32); fm[16:240,x0:x1]=1
fm=np.asarray(Image.fromarray((fm*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[...,None]/255
fm[:16]=0
a=o*(1-fm)+a*fm
# mur de droite (face est) : effacer les restes des plantes
for y in range(150,252):
    a[y,1237:1256]=o[260+((y-150)%60),1237:1256]
# --- pots de fleurs : contour dessiné à la main + détourage des plumes sur le mur
Z=[(60,190),(130,70),(240,80),(350,100),(370,260),(320,400),(300,440),(350,450),(400,520),(380,600),(320,640),(280,700),(270,740),(180,750),(175,680),(140,660),(70,640),(65,560),(100,460),(70,380),(40,240)]
poly=[(1150+x/4,40+y/4) for x,y in Z]
px0,py0,px1,py1=1150,40,1255,232
pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).polygon(poly,fill=255)
pm=np.asarray(pm).astype(np.float32)/255
wallc=o[60:100,1100:1140].reshape(-1,3).mean(0)
key=np.clip((np.abs(o-wallc).sum(-1)-18)/30,0,1)
rows=np.arange(H)[:,None]
alpha=np.where(rows<150,pm*key,pm)
alpha=(np.asarray(Image.fromarray((alpha*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))))
plants=im.convert('RGBA').crop((px0,py0,px1,py1)); plants.putalpha(Image.fromarray(alpha).crop((px0,py0,px1,py1)))
bg=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
def drop(layer,off=(8,12),op=0.45,blur=10):
    global bg
    sh=layer.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*op))
    l=Image.new('RGBA',(W,H),(30,22,14,0)); l.putalpha(ImageChops.offset(sh,*off)); bg=Image.alpha_composite(bg,l)
# --- pots déplacés vers le radiateur (le long du mur de droite)
pl=Image.new('RGBA',(W,H),(0,0,0,0)); pl.alpha_composite(plants,(px0-2,py0+112))
drop(pl,(6,8),0.35,6); bg=Image.alpha_composite(bg,pl)
# --- meuble TV tourné dans l'autre sens (bout gauche contre le mur)
big=unit.rotate(-14,center=(819,165),translate=(24,0),resample=Image.BICUBIC)
drop(big); bg=Image.alpha_composite(bg,big)
bg.convert('RGB').save('/tmp/salon/salon-room.png')
bg.convert('RGB').crop((740,0,1300,420)).resize((1120,840)).save('/tmp/salon/tvz.png')
