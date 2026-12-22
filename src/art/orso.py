"""ORSO brand source: the wordmark, the claw mark and every icon size.
Shapes are polygons on a 100-unit cap height, drawn upright, then slanted 10 degrees. Not a font.
Run: python3 src/art/orso.py   -> writes brand/logo, brand/icons and the web icons in the repo root and src/site.
"""
import os,sys,struct,math
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));BR=os.path.join(ROOT,'brand')
RED,WHITE,BLACK,BG='#e5383b','#f3f4f6','#0e0f12','#0e0f12'
SK=math.tan(math.radians(10))
O='M26,0 H72 L86,14 V74 L60,100 H14 L0,86 V26 Z M32,22 L22,32 V74 L26,78 H54 L64,68 V26 L60,22 Z'
R='M0,0 H62 L86,24 V46 L69,63 L88,100 H62 L45,67 H22 V100 H0 Z M22,22 V46 H55 L64,37 V31 L55,22 Z'
S='M22,0 H98 L84,22 H31 L0,41 V22 Z M0,50 L25,34 L86,50 L61,66 Z M64,100 H-12 L2,78 H55 L86,59 V78 Z'
LET=[(O,0,0),(R,100,0),(S,210,1),(O,316,0)]            # path, x, is the red letter
# The fade: light from the top right on every letter, in each letter's own box (same numbers in app_v9.js, logoSvg and drawLogo).
# Only the brand colours fade. One-colour logos and the small mark stay flat.
FADE={RED:[(0,'#ff6a5a'),(.45,'#e5383b'),(1,'#96191e')],WHITE:[(0,'#ffffff'),(.45,'#f3f4f6'),(1,'#b4bac5')]}
_N=[0]
def fade(col,x1,rx):                                   # -> (defs, fill). x1 = right edge, rx = 1.3 x width
    if col not in FADE:return '',col
    _N[0]+=1;i=f'of{_N[0]}'                            # own id each time, so several logos on one page never share one
    return f'<defs><radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate({x1} 0) scale({rx} 120)">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in FADE[col])+'</radialGradient></defs>',f'url(#{i})'
def word(white=WHITE,red=RED):
    d1,white=fade(white,88,114.4);d2,red=fade(red,98,143)
    return d1+d2+''.join(f'<path transform="translate({x},0)" d="{p}" fill="{red if r else white}" fill-rule="evenodd"/>' for p,x,r in LET)
def wordmark(white=WHITE,red=RED,cls='',pad=0):
    return f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {422+2*pad} {100+2*pad}" role="img" aria-label="ORSO"><g transform="translate(18,0) skewX(-10)">{word(white,red)}</g></svg>'
# ---- the claw mark: the O silhouette, torn by three slashes (real shapes, no mask) ----
OCT=[(26,0),(72,0),(86,14),(86,74),(60,100),(14,100),(0,86),(0,26)]
def clip(poly,a,b,keep):                               # keep the part left (-1) or right (+1) of the line a->b
    side=lambda p:((p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0]))*keep
    out=[]
    for i,p in enumerate(poly):
        q=poly[(i+1)%len(poly)];sp,sq=side(p),side(q)
        if sp>=0:out.append(p)
        if (sp>=0)!=(sq>=0):
            t=sp/(sp-sq);out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
    return out
def claw(small=False):
    cuts=[(x+34,x+43,x+9,x+13) for x in (-4,18,40)] if not small else [(x+33,x+46,x+6,x+17) for x in (4,33)]   # top left/right, bottom left/right
    parts=[];rest=OCT
    for tl,tr,bl,br in cuts:
        parts.append(clip(rest,(tl,-22),(bl,122),-1));rest=clip(rest,(tr,-22),(br,122),1)
    parts.append(rest)
    return ' '.join('M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in p)+' Z' for p in parts if len(p)>2)
def mark(fill=RED,small=False):
    d,fill=('',fill) if small else fade(fill,86,111.8)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 104 100" role="img" aria-label="ORSO mark"><g transform="translate(17.6,0) skewX(-10)">{d}<path d="{claw(small)}" fill="{fill}"/></g></svg>'
def icon(bg=BG,fill=RED,size=.56,small=False):        # size = mark height as a share of the icon
    d,fill=('',fill) if small else fade(fill,86,111.8)
    k=size*5.12;b='' if bg is None else f'<rect width="512" height="512" fill="{bg}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{b}<g transform="translate(256,256) scale({k:.4f}) skewX(-10) translate(-43,-50)">{d}<path d="{claw(small)}" fill="{fill}"/></g></svg>'
def w(path,txt):
    os.makedirs(os.path.dirname(path),exist_ok=True);open(path,'w',encoding='utf-8').write(txt)
def shots(jobs):
    """jobs: (svg, width, height, out path, transparent)"""
    sys.path.insert(0,os.path.join(ROOT,'src','tests'))
    from chrome import CHROME,ARGS
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=CHROME,args=ARGS);bad=[]
        g=b.new_page(viewport={'width':max(j[1] for j in jobs),'height':max(j[2] for j in jobs)})    # one fixed window: resizing it between shots can tear small icons
        q=b.new_page(viewport={'width':64,'height':64})
        for svg,W,H,out,tr in jobs:
            os.makedirs(os.path.dirname(out),exist_ok=True)
            g.set_content(f'<style>*{{margin:0}}html,body{{background:transparent}}svg{{display:block;width:{W}px;height:{H}px}}</style>{svg}')
            g.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');g.screenshot(path=out,omit_background=tr,clip={'x':0,'y':0,'width':W,'height':H})
            # check the file: draw it and the vector on the same grid and compare
            import base64
            d=q.evaluate("""async([a,b,W,H])=>{const L=s=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=j;i.src=s}),D=async s=>{const i=await L(s),c=document.createElement('canvas');c.width=c.height=48;const x=c.getContext('2d');x.imageSmoothingQuality='high';x.fillStyle='#808080';x.fillRect(0,0,48,48);const t=document.createElement('canvas');t.width=W;t.height=H;t.getContext('2d').drawImage(i,0,0,W,H);x.drawImage(t,0,0,48,48);return x.getImageData(0,0,48,48).data};const p=await D(a),v=await D(b);let e=0;for(let i=0;i<p.length;i++)e+=Math.abs(p[i]-v[i]);return e/p.length}""",
              ['data:image/png;base64,'+base64.b64encode(open(out,'rb').read()).decode(),'data:image/svg+xml;base64,'+base64.b64encode(svg.replace('<svg ',f'<svg width="{W}" height="{H}" ',1).encode()).decode(),W,H]) if svg.startswith('<svg') else 0
            if d>5:bad.append((out,round(d,1)))
        b.close()
        print('checked',len(jobs),'images, bad:',bad);assert not bad
def main():
    L=os.path.join(BR,'logo');I=os.path.join(BR,'icons');J=[]
    for n,a,b in [('wordmark-on-dark',WHITE,RED),('wordmark-on-light',BLACK,RED),('wordmark-white',"#ffffff","#ffffff"),('wordmark-black',"#000000","#000000")]:
        s=wordmark(a,b);w(f'{L}/orso-{n}.svg',s);J.append((s,1688,400,f'{L}/orso-{n}.png',True))
    for n,f in [('mark-red',RED),('mark-white','#ffffff'),('mark-black','#000000')]:
        s=mark(f);w(f'{L}/orso-{n}.svg',s);J.append((s,1040,1000,f'{L}/orso-{n}.png',True))
    s=mark(RED,True);w(f'{L}/orso-mark-small.svg',s)
    w(f'{I}/icon.svg',icon());w(f'{I}/favicon.svg',icon(size=.74,small=True))
    J+=[(icon(),1024,1024,f'{I}/store/app-store-1024.png',False),(icon(),512,512,f'{I}/store/google-play-512.png',False)]
    for z in (180,192,512):J.append((icon(),z,z,f'{I}/web/icon-{z}.png',False))
    J.append((icon(size=.48),512,512,f'{I}/web/icon-maskable-512.png',False))
    for z in (16,32,48):J.append((icon(size=.74,small=True),z,z,f'{I}/web/favicon-{z}.png',False))
    for z in (40,58,60,80,87,120,152,167,180):J.append((icon(small=z<50,size=.7 if z<50 else .56),z,z,f'{I}/ios/icon-{z}.png',False))
    J+=[(icon(None,RED),1024,1024,f'{I}/ios/icon-1024-dark.png',True),(icon('#000000','#ffffff'),1024,1024,f'{I}/ios/icon-1024-tinted.png',False)]
    for d,k in (('mdpi',1),('hdpi',1.5),('xhdpi',2),('xxhdpi',3),('xxxhdpi',4)):
        A=f'{I}/android/mipmap-{d}';z=int(48*k);f=int(108*k)
        J+=[(icon(),z,z,f'{A}/ic_launcher.png',False),(icon(None,RED,.38),f,f,f'{A}/ic_launcher_foreground.png',True),(icon(None,'#ffffff',.38),f,f,f'{A}/ic_launcher_monochrome.png',True),(icon(None,'#ffffff',.8),int(24*k),int(24*k),f'{I}/android/drawable-{d}/ic_notification.png',True)]
    X=os.path.join(BR,'splash')
    def splash(W,H,ww):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{BG}"/><svg x="{(W-ww)/2}" y="{(H-ww/4.22)/2}" width="{ww}" height="{ww/4.22}" viewBox="0 0 422 100"><g transform="translate(18,0) skewX(-10)">{word()}</g></svg></svg>'
    J+=[(splash(2732,2732,760),2732,2732,f'{X}/splash-square-2732.png',False),(splash(1320,2868,820),1320,2868,f'{X}/splash-iphone-1320x2868.png',False),(splash(1080,1920,660),1080,1920,f'{X}/splash-android-1080x1920.png',False)]
    for z in (1,2,3):J.append((wordmark(),190*z,45*z,f'{I}/ios/live-activity-logo@{z}x.png',True))
    for z in (1,2,3):J.append((wordmark(),228*z,54*z,f'{I}/ios/splash-logo@{z}x.png',True))    # the iPhone splash centres this small logo; a full-screen picture is too big for iOS and shows black
    shots(J)
    png=[open(f'{I}/web/favicon-{z}.png','rb').read() for z in (16,32,48)];off=6+16*3;h=struct.pack('<HHH',0,1,3)
    for z,p in zip((16,32,48),png):h+=struct.pack('<BBBBHHII',z,z,0,0,1,32,len(p),off);off+=len(p)
    open(f'{I}/web/favicon.ico','wb').write(h+b''.join(png))
    print(len(J),'images')
if __name__=='__main__':main()
