from PIL import Image;import numpy as np;from scipy import ndimage as nd
W,H=860,920
src=Image.open('src.png').convert('RGB').resize((W,H),Image.LANCZOS);a=np.array(src).astype(float);L=a.mean(2)
fill=L>=49
sil=nd.binary_fill_holes(nd.binary_closing(L>24,iterations=3))
sil=nd.binary_opening(sil,iterations=1)
lab,n=nd.label(fill&sil);print('regions',n)
# male refs
mb=np.array(Image.open('/home/claude/ov/site/img/b-base.webp'))[...,3]>40
MU=['Chest','Back','Shoulders','Biceps','Triceps','Core','Glutes','Quads','Calves','Hamstrings']
mm={m:np.array(Image.open(f'/home/claude/ov/site/img/b-{m}.webp'))[...,3].astype(float) for m in MU}
def bbox(m,x0,x1):
    ys,xs=np.nonzero(m[:,x0:x1]);return xs.min()+x0,xs.max()+x0,ys.min(),ys.max()
half=W//2
FB=[bbox(sil,0,half),bbox(sil,half,W)];MB=[bbox(mb,0,half),bbox(mb,half,W)]
print(FB,MB)
assign={};sizes=nd.sum(np.ones_like(L),lab,range(1,n+1))
yy,xx=np.indices(L.shape)
for r in range(1,n+1):
    if sizes[r-1]<25:continue
    m=lab==r;ys=yy[m];xs=xx[m];side=0 if xs.mean()<half else 1
    f=FB[side];g=MB[side]
    mx=((xs-f[0])/(f[1]-f[0])*(g[1]-g[0])+g[0]).round().astype(int).clip(0,W-1)
    my=((ys-f[2])/(f[3]-f[2])*(g[3]-g[2])+g[2]).round().astype(int).clip(0,H-1)
    sc={k:mm[k][my,mx].mean() for k in MU};best=max(sc,key=sc.get)
    assign[r]=best if sc[best]>60 else None
np.save('lab.npy',lab);np.save('sil.npy',sil)
import json;json.dump({str(k):v for k,v in assign.items()},open('assign.json','w'))
COL={'Chest':(229,56,59),'Back':(47,107,255),'Shoulders':(245,197,24),'Biceps':(47,191,113),'Triceps':(180,90,255),'Core':(255,140,0),'Glutes':(0,200,200),'Quads':(255,90,180),'Calves':(150,220,60),'Hamstrings':(120,160,255)}
out=a.copy()
for r,mname in assign.items():
    if mname:out[lab==r]=out[lab==r]*.3+np.array(COL[mname])*.7
img=Image.fromarray(out.astype(np.uint8))
from PIL import ImageDraw;d=ImageDraw.Draw(img)
for r in assign:
    cy,cx=nd.center_of_mass(lab==r)
    d.text((cx-6,cy-5),str(r),fill=(255,255,255))
img.save('review.png');print(sum(1 for v in assign.values() if v),'assigned of',len(assign))
