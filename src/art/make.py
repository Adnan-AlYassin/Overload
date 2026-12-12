from PIL import Image,ImageFilter;import numpy as np,json;from scipy import ndimage as nd
W,H=860,920
src=Image.open('src.png').convert('RGB').resize((W,H),Image.LANCZOS);a=np.array(src).astype(float);L=a.mean(2)
lab=np.load('lab.npy');sil=np.load('sil.npy')
A={int(k):v for k,v in json.load(open('assign.json')).items()}
A[317]='Triceps'
for r in (516,517,535,537):A[r]='Quads'
silA=np.array(Image.fromarray((sil*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)))
base=np.dstack([a,silA]).astype(np.uint8);Image.fromarray(base,'RGBA').save('/home/claude/ov/site/img/bf-base.webp',quality=90)
dk=np.clip((56-L)/(56-20),0,1)*sil
lines=np.zeros((H,W,4),np.uint8);lines[...,0]=14;lines[...,1]=16;lines[...,2]=22;lines[...,3]=(dk*255).astype(np.uint8)
Image.fromarray(lines,'RGBA').save('/home/claude/ov/site/img/bf-lines.webp',quality=90)
MU=['Chest','Back','Shoulders','Biceps','Triceps','Core','Glutes','Quads','Calves','Hamstrings']
for m in MU:
    rs=[r for r,v in A.items() if v==m];msk=np.isin(lab,rs)
    msk=nd.binary_dilation(msk,iterations=3)&sil
    al=np.array(Image.fromarray((msk*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)))
    o=np.zeros((H,W,4),np.uint8);o[...,:3]=255;o[...,3]=al
    Image.fromarray(o,'RGBA').save(f'/home/claude/ov/site/img/bf-{m}.webp',quality=90)
print('ok')
