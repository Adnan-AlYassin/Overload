"""STRENZ brand source: the wordmark, the torn Z mark and every icon size.
Shapes are polygons on a 100-unit cap height, drawn upright, then slanted 10 degrees. Not a font.
Run: python3 src/art/strenz.py   -> writes brand/logo, brand/icons and the web icons in the repo root and src/site.
"""
import os,sys,struct,math
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));BR=os.path.join(ROOT,'brand')
RED,WHITE,BLACK,BG='#e5383b','#f3f4f6','#0e0f12','#0e0f12'
SK=math.tan(math.radians(10))
# letter: (path, width). 22-unit strokes, straight cuts only. The Z is torn into three slashes.
P={'S':('M24,0 H90 L79,22 H31 L22,30 V35 L27,39 H70 L84,53 V77 L61,100 H0 L11,78 H53 L62,69 V65 L58,61 H14 L0,47 V24 Z',84),
'T':('M8,0 H88 L77,22 H55 V100 H33 V22 H-3 Z',82),
'R':('M0,0 H62 L86,24 V46 L69,63 L88,100 H62 L45,67 H22 V100 H0 Z M22,22 V46 H55 L64,37 V31 L55,22 Z',88),
'E':('M0,0 H78 L67,22 H22 V39 H64 L54,61 H22 V78 H76 L65,100 H0 Z',72),
'N':('M0,0 H25 L62,60 V0 H84 V100 H59 L22,40 V100 H0 Z',84),
'Z':('M8,0 H92 V13 L83,22 H-3 Z M87,28 L34,72 H-2 L51,28 Z M-6,78 H86 L75,100 H-6 V87 Z',92)}
ZP=P['Z'][0]
ZS='M8,0 H92 V11 L83,20 H-2 Z M86,31 L39,69 H-2 L45,31 Z M-6,80 H86 L76,100 H-6 Z'     # small Z: wider cuts, for icons under 50 px
LET=[('S',0),('T',94),('R',186),('E',285),('N',371),('Z',474)]            # letter, x. Only the Z is red
W0=W=588                                                                     # logo width at 100 high
# The fade: light from the top right on every letter, in each letter's own box (same numbers in app_v9.js, LGF).
# Only the brand colours fade. One-colour logos and the small mark stay flat.
FADE={RED:[(0,'#ff6a5a'),(.45,'#e5383b'),(1,'#96191e')],WHITE:[(0,'#ffffff'),(.45,'#f3f4f6'),(1,'#b4bac5')]}
_N=[0]
def fade(col,x1,rx):                                   # -> (defs, fill). x1 = right edge, rx = 1.3 x width
    if col not in FADE:return '',col
    _N[0]+=1;i=f'of{_N[0]}'                            # own id each time, so several logos on one page never share one
    return f'<defs><radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate({x1} 0) scale({rx} 120)">'+''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o,c in FADE[col])+'</radialGradient></defs>',f'url(#{i})'
def word(white=WHITE,red=RED):
    o=''
    for k,x in LET:
        p,wd=P[k];d,f=fade(red if k=='Z' else white,wd,wd*(1.4 if k=='Z' else 1.3));o+=f'<g transform="translate({x},0)">{d}<path d="{p}" fill="{f}" fill-rule="evenodd"/></g>'
    return o
def wordmark(white=WHITE,red=RED,cls='',pad=0):
    return f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {W+2*pad} {100+2*pad}" role="img" aria-label="STRENZ"><g transform="translate(20,0) skewX(-10)">{word(white,red)}</g></svg>'
# ---- the mark: the torn red Z ----
def mark(fill=RED,small=False):
    d,fill=('',fill) if small else fade(fill,92,128.8)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 118 100" role="img" aria-label="STRENZ mark"><g transform="translate(24.8,0) skewX(-10)">{d}<path d="{ZS if small else ZP}" fill="{fill}"/></g></svg>'
def icon(bg=BG,fill=RED,size=.56,small=False):        # size = mark height as a share of the icon
    d,fill=('',fill) if small else fade(fill,92,128.8)
    k=size*5.12;b='' if bg is None else f'<rect width="512" height="512" fill="{bg}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">{b}<g transform="translate(256,256) scale({k:.4f}) skewX(-10) translate(-43,-50)">{d}<path d="{ZS if small else ZP}" fill="{fill}"/></g></svg>'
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
        s=wordmark(a,b);w(f'{L}/strenz-{n}.svg',s);J.append((s,2352,400,f'{L}/strenz-{n}.png',True))
    for n,f in [('mark-red',RED),('mark-white','#ffffff'),('mark-black','#000000')]:
        s=mark(f);w(f'{L}/strenz-{n}.svg',s);J.append((s,1180,1000,f'{L}/strenz-{n}.png',True))
    s=mark(RED,True);w(f'{L}/strenz-mark-small.svg',s)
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
    def splash(W,H,ww):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{BG}"/><svg x="{(W-ww)/2}" y="{(H-ww/5.88)/2}" width="{ww}" height="{ww/5.88}" viewBox="0 0 {W0} 100"><g transform="translate(20,0) skewX(-10)">{word()}</g></svg></svg>'
    J+=[(splash(2732,2732,760),2732,2732,f'{X}/splash-square-2732.png',False),(splash(1320,2868,820),1320,2868,f'{X}/splash-iphone-1320x2868.png',False),(splash(1080,1920,660),1080,1920,f'{X}/splash-android-1080x1920.png',False)]
    for z in (1,2,3):J.append((wordmark(),200*z,34*z,f'{I}/ios/live-activity-logo@{z}x.png',True))
    for z in (1,2,3):J.append((wordmark(),247*z,42*z,f'{I}/ios/splash-logo@{z}x.png',True))    # the iPhone splash centres this small logo; a full-screen picture is too big for iOS and shows black
    shots(J)
    png=[open(f'{I}/web/favicon-{z}.png','rb').read() for z in (16,32,48)];off=6+16*3;h=struct.pack('<HHH',0,1,3)
    for z,p in zip((16,32,48),png):h+=struct.pack('<BBBBHHII',z,z,0,0,1,32,len(p),off);off+=len(p)
    open(f'{I}/web/favicon.ico','wb').write(h+b''.join(png))
    print(len(J),'images')
if __name__=='__main__':main()
