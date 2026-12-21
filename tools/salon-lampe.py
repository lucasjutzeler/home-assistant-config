from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math
im=Image.open('/tmp/salon/_erased2.png').convert('RGB')
W,H=im.size; cx,cy=1196,774
def lay(): return Image.new('RGBA',(W,H),(0,0,0,0))
base=im.convert('RGBA')
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse([cx-110,cy-110,cx+110,cy+110],fill=70)
glow=glow.filter(ImageFilter.GaussianBlur(40)); l=Image.new('RGBA',(W,H),(255,214,150,0)); l.putalpha(glow); base=Image.alpha_composite(base,l)
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([cx-42+8,cy-42+10,cx+42+8,cy+42+10],radius=12,fill=170)
sh=sh.filter(ImageFilter.GaussianBlur(9)); l=Image.new('RGBA',(W,H),(30,22,14,0)); l.putalpha(sh); base=Image.alpha_composite(base,l)
d=ImageDraw.Draw(base)
d.rounded_rectangle([cx-42,cy-42,cx+42,cy+42],radius=13,fill=(246,245,242),outline=(205,203,199),width=2)
d.rounded_rectangle([cx-38,cy-38,cx+38,cy+38],radius=10,outline=(255,255,255),width=2)
r1,r2=44,26
sd=lay(); ImageDraw.Draw(sd).ellipse([cx-r1+5,cy-r1+7,cx+r1+5,cy+r1+7],fill=(20,15,10,90)); sd=sd.filter(ImageFilter.GaussianBlur(6)); base=Image.alpha_composite(base,sd)
yy,xx=np.mgrid[0:2*r1,0:2*r1].astype(np.float32); rr=np.hypot(xx-r1,yy-r1)
t=np.clip((rr-r2)/(r1-r2),0,1)
col=np.zeros((2*r1,2*r1,4),np.float32)
col[...,:3]=np.array([236,222,196])*(1-t[...,None])+np.array([204,186,158])*t[...,None]
col[...,:3]+=((xx-yy)/(2*r1)*-10)[...,None]; col[...,3]=(rr<=r1)*255
base.alpha_composite(Image.fromarray(np.clip(col,0,255).astype(np.uint8),'RGBA'),(cx-r1,cy-r1))
d=ImageDraw.Draw(base)
d.ellipse([cx-r1,cy-r1,cx+r1,cy+r1],outline=(186,168,140),width=2)
d.line([(cx-r2*0.7,cy+r2*0.7),(cx-r1*0.7,cy+r1*0.7)],fill=(225,212,188),width=2)
d.ellipse([cx-r2,cy-r2,cx+r2,cy+r2],fill=(252,246,232),outline=(175,165,150),width=2)
g=lay(); ImageDraw.Draw(g).ellipse([cx-16,cy-16,cx+16,cy+16],fill=(255,240,200,200)); g=g.filter(ImageFilter.GaussianBlur(6)); base=Image.alpha_composite(base,g); d=ImageDraw.Draw(base)
for a_ in (45,135,225,315):
    d.line([(cx,cy),(cx+r2*math.cos(math.radians(a_)),cy+r2*math.sin(math.radians(a_)))],fill=(200,195,188),width=1)
d.ellipse([cx-8,cy-8,cx+8,cy+8],fill=(255,252,240),outline=(240,225,190))
base.convert('RGB').save('/tmp/salon/salon-room.png')
base.convert('RGB').crop((1050,480,1300,836)).resize((500,712)).save('/tmp/salon/corner.png')
