"""STRENZ brand kit: store pictures, social images and the one-page guide (brand/index.html).
Run after art/strenz.py and build.py. It takes its own pictures of the built app, with sample data in a test browser.
python3 src/art/strenz_kit.py"""
import sys,os,base64,shutil,tempfile,subprocess
from strenz import *
UI=tempfile.mkdtemp();F=os.path.join(ROOT,'src','fonts')
b64=lambda p:base64.b64encode(open(p,'rb').read()).decode()
FONTS=''.join(f"@font-face{{font-family:'{n}';font-weight:{wt};src:url(data:font/woff2;base64,{b64(os.path.join(F,f))}) format('woff2');{u}}}" for n,wt,f,u in [('BS',800,'big-shoulders-display-latin-800-normal.woff2',''),('DM',400,'dm-sans-latin-400-normal.woff2',''),('DM',700,'dm-sans-latin-700-normal.woff2',''),('AR',400,'ar-400.woff2','unicode-range:U+0600-06FF;'),('AR',700,'ar-700.woff2','unicode-range:U+0600-06FF;')])
SEED="""l=>{let i=1;S.profile={name:'Adnan',units:'metric',sex:'m',days:4,goals:['strength'],need:8};S.in=true;S.fx1=true;S.demo=false;S.ws=null;S.lang=l;S.lifts=[];S.runs=[];S.sleep=[];S.wl=[];S.jr={};S.jm={};S.lastBk=today;S.hideGs=1;
const P=[['Bench','OHP','Row'],['Squat','Deadlift'],['Bench','Row','OHP']],W={Bench:80,OHP:45,Row:60,Squat:110,Deadlift:140};let k=0;for(let d=27;d>=2;d--){if(d%2===0)P[k++%3].forEach(e=>{for(let s=0;s<4;s++)S.lifts.push({id:i++,d:ago(d),ex:e,w:W[e]-(d>13?5:0),r:8})});if(d%5===0)S.runs.push({id:i++,d:ago(d),km:5+d%3,sec:1700+d*9,min:29})}
for(let d=0;d<21;d++){S.sleep.push({d:ago(d),h:[7.8,8.1,7.6,8.2,7.4,8,8.3][d%7]});if(d<12){S.jr[ago(d)]=['x'];S.jm[ago(d)]={e:7,s:3}}}S.thm='dark';applyDir();save();SH=null;render()}"""
CARD={'name':'Push Pull','d':'2026-12-28','sec':3120,'vol':5900,'sets':12,'prs':[{'e':'Bench Press','w':80,'r':5}],'ex':[{'e':e,'s':[{'w':w_,'r':8,'t':'n'}]*n} for e,n,w_ in [('Bench Press',4,80),('Barbell Row',3,60),('Overhead Press',3,45),('Lat Pulldown',2,55)]]}
def screens():                                      # real app screens and share cards -> UI
    sys.path.insert(0,os.path.join(ROOT,'src','tests'))
    from chrome import CHROME,ARGS
    from playwright.sync_api import sync_playwright
    import time
    srv=subprocess.Popen([sys.executable,'-m','http.server','8779','-d',os.path.join(ROOT,'src','site')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path=CHROME,args=ARGS);g=b.new_context(viewport={'width':408,'height':844},device_scale_factor=2.5,service_workers='block').new_page();g.goto('http://localhost:8779/');g.wait_for_timeout(900)
            png=lambda n,u:open(f'{UI}/{n}.png','wb').write(base64.b64decode(u.split(',')[1]))
            for l in ('en','ar'):
                g.evaluate(SEED,l);g.wait_for_timeout(1300);g.screenshot(path=f'{UI}/{l}_home.png')
                for n,k in (('start','start'),('hist','hist')):g.evaluate("k=>{SH={k};sheet()}",k);g.wait_for_timeout(900);g.screenshot(path=f'{UI}/{l}_{n}.png')
                png(f'{l}_workout',g.evaluate("s=>sumCard(s).toDataURL('image/png')",CARD))
            open(f'{UI}/bell.svg','w').write(g.evaluate("bell(100)"))
            g.evaluate("()=>{S.lang='en';applyDir();window.shareCanvas=c=>{window._c=c.toDataURL('image/png')};const route=[];for(let i=0;i<=140;i++){const a=i/140*6.283,r=.0065*(1+.22*Math.sin(3*a)+.1*Math.cos(5*a));route.push([31.21+r*Math.sin(a),29.92+r*1.35*Math.cos(a),i*12])}shareRun({d:'2026-12-28',km:5.2,sec:1711,route})}")
            png('run',g.evaluate("window._c"));b.close()
    finally:srv.terminate()
screens();BELL=open(f'{UI}/bell.svg',encoding='utf-8').read()
TAG='Quietly strong.';TAGA='قوي من غير دوشة.'
def page(W,H,body,css=''):
    return f'<style>{FONTS}*{{box-sizing:border-box;margin:0}}.pg{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:{BG};color:{WHITE};font-family:DM,AR,sans-serif}}.pg svg{{width:100%!important;height:auto!important;display:block}}{css}</style><div class="pg">{body}</div>'
def frame(lang,head,shot):
    ar=lang=='ar';hf='font:700 118px/1.25 AR;' if ar else 'font:800 176px/.92 BS;text-transform:uppercase;transform:skewX(-10deg);letter-spacing:.005em;'
    return page(1320,2868,f'<div class="gl"></div><div style="width:300px;margin:120px auto 0">{wordmark()}</div><div class="h" dir="{"rtl" if ar else "ltr"}">{head}</div><img src="data:image/png;base64,{b64(f"{UI}/{lang}_{shot}.png")}">',
      f'.pg>.gl{{position:absolute;inset:0;background:radial-gradient(1100px 900px at 85% -5%,#7a1418aa,transparent 70%)}}.pg>div{{position:relative}}.pg>.gl{{position:absolute}}.h{{{hf}text-align:center;margin:80px 60px 0;height:340px;display:flex;align-items:center;justify-content:center;flex-direction:column}}img{{position:absolute;left:150px;top:760px;width:1020px;border-radius:120px 120px 0 0;border:14px solid #323640;border-bottom:0}}')
def cover(W,H,ww,bw,tag=True):
    return page(W,H,f'<div class="c"><div style="width:{ww}px">{wordmark()}</div><div style="width:{bw}px;margin-top:{ww*.1}px">{BELL}</div></div>',f'.pg{{background:radial-gradient({W*.7}px {H*1.3}px at 100% 0,#5a1115,transparent 72%),{BG}}}.c{{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center}}')
FR=[('home','Know when<br>to go heavy','اعرف إمتى تتقّل<br>وإمتى ترتاح'),('start','Lift and run.<br>One app.','حديد وجري<br>في مكان واحد'),('hist','Every set<br>counts','كل مجموعة<br>محسوبة')]
def main():
    J=[]
    for i,(s,e,a) in enumerate(FR,1):J+=[(frame('en',e,s),1320,2868,f'{BR}/store/en-{i}-{s}.png',False),(frame('ar',a,s),1320,2868,f'{BR}/store/ar-{i}-{s}.png',False)]
    J+=[(cover(1024,500,430,340),1024,500,f'{BR}/store/google-play-feature-1024x500.png',False),(cover(1500,500,460,350),1500,500,f'{BR}/social/cover-x-1500x500.png',False),(cover(1640,624,560,430),1640,624,f'{BR}/social/cover-facebook-1640x624.png',False),
        (page(1080,1080,f'<div style="position:absolute;left:290px;top:290px;width:500px">{mark()}</div>'),1080,1080,f'{BR}/social/profile-1080.png',False)]
    shots(J)
    os.makedirs(f'{BR}/share-cards',exist_ok=True)
    for a,b in (('en_workout','workout-en'),('ar_workout','workout-ar'),('run','run')):shutil.copy(f'{UI}/{a}.png',f'{BR}/share-cards/{b}.png')

def thumb(paths):                                   # small JPEGs so the guide stays one light file
    from chrome import CHROME,ARGS
    from playwright.sync_api import sync_playwright
    o={}
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=CHROME,args=ARGS);g=b.new_page()
        for f,wd in paths:o[f]=g.evaluate("""async([u,w])=>{const i=new Image;i.src=u;await i.decode();const c=document.createElement('canvas');c.width=w;c.height=Math.round(w*i.height/i.width);const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(i,0,0,c.width,c.height);return c.toDataURL('image/jpeg',.86)}""",['data:image/png;base64,'+b64(f'{BR}/{f}'),wd])
        b.close()
    return o
def guide():
    st=[f'store/{l}-{i}-{s}.png' for l in('en','ar') for i,(s,_,_) in enumerate(FR,1)]
    im=thumb([(s,420) for s in st]+[('share-cards/workout-en.png',560),('share-cards/workout-ar.png',560),('share-cards/run.png',560),('social/cover-x-1500x500.png',1100),('social/profile-1080.png',420),('splash/splash-iphone-1320x2868.png',420)])
    I=lambda f,c='',a='':f'<img class="{c}" src="{im[f]}" alt="{a}">'
    CO=[('Night','#0e0f12','Background'),('Card','#17191e','Cards'),('Raised','#22252c','Buttons, inputs'),('Line','#323640','Borders'),('Chalk','#f3f4f6','Text, letters'),('Steel','#8a909c','Small text')]
    PL=[('STRENZ Red','#e5383b','25'),('Blue','#2f6bff','20'),('Yellow','#f5c518','15'),('Green','#2fbf71','10'),('White','#eceff4','5')]
    sw=lambda n,h,u:f'<div class="sw"><i style="background:{h}"></i><b>{n}</b><span>{h.upper()}</span><span>{u}</span></div>'
    ic=lambda z,s=False,r=.225:f'<div class="ic" style="width:{z}px;height:{z}px;border-radius:{z*r}px">{icon(size=.74 if s else .56,small=s)}</div>'
    bad=[(f'<div style="transform:scaleX(1.35) scaleY(.8)">{wordmark()}</div>','Don’t stretch it'),(f'<div>{wordmark("#2f6bff","#f5c518")}</div>','Don’t change the colours'),(f'<div style="transform:rotate(-12deg)">{wordmark()}</div>','Don’t rotate it'),('<div style="font:800 64px/1 BS;text-align:center">STRENZ</div>','Don’t type it in a font'),(f'<div style="position:relative"><div style="position:absolute;inset:0;transform:translate(9px,9px)">{wordmark("#7a1418","#2f6bff")}</div><div style="position:relative">{wordmark()}</div></div>','Don’t add shadows or effects'),(f'<div style="background:linear-gradient(120deg,#f5c518,#2fbf71 50%,#2f6bff);margin:-34px;padding:34px">{wordmark()}</div>','Don’t put it on busy colours')]
    h=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>STRENZ brand guide</title><meta name="robots" content="noindex"><link rel="icon" href="data:image/svg+xml;base64,{base64.b64encode(icon(size=.74,small=True).encode()).decode()}"><style>{FONTS}
*{{box-sizing:border-box}}html{{color-scheme:dark}}body{{margin:0;overflow-x:hidden;background:#0b0c0f;color:#f3f4f6;font:400 17px/1.6 DM,AR,system-ui,sans-serif;-webkit-font-smoothing:antialiased}}
.hero{{min-height:92vh;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:40px 24px;background:radial-gradient(70vw 90vh at 100% 0,#5a1115,transparent 72%)}}.hero .l{{width:min(560px,76vw)}}.hero .b{{width:min(430px,60vw);margin-top:44px}}.hero p{{margin:52px 0 0;color:#8a909c;font-size:19px}}svg{{display:block;width:100%;height:auto}}
section{{max-width:1120px;margin:0 auto;padding:96px 24px 0}}h2{{font:800 clamp(48px,8vw,84px)/.95 BS;text-transform:uppercase;transform:skewX(-10deg);transform-origin:0 100%;margin:0 0 22px}}h3{{font-size:17px;margin:44px 0 16px}}p{{max-width:62ch;margin:0 0 14px}}.m{{color:#a2a8b3}}
.g{{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr))}}.p{{background:#17191e;border-radius:22px;padding:34px;display:flex;align-items:center;justify-content:center;min-height:190px;overflow:hidden}}.p>div{{width:100%;max-width:300px}}.lt{{background:#f3f4f6}}.rd{{background:#e5383b}}
figure{{margin:0}}figcaption{{color:#a2a8b3;font-size:15px;margin-top:10px}}
.tg{{display:grid;grid-template-columns:1fr 1fr;gap:0 40px;border-top:1px solid #323640}}.tg>*{{padding:18px 0;border-bottom:1px solid #323640;font-size:22px}}.tg [dir=rtl]{{text-align:right}}
.clear{{position:relative;padding:52px;border:1px dashed #5b606c;border-radius:4px;max-width:520px!important}}.clear>div{{outline:1px dashed #e5383b}}
.ics{{display:flex;gap:26px;align-items:flex-end;flex-wrap:wrap}}.ic{{overflow:hidden;flex:none;box-shadow:0 0 0 1px #2a2d35}}
.sws{{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}}.sw{{display:flex;flex-direction:column;font-size:15px}}.sw i{{height:110px;border-radius:18px;margin-bottom:12px;border:1px solid #ffffff14}}.sw span{{color:#a2a8b3}}
.ty{{border-top:1px solid #323640;padding:26px 0}}.ty small{{display:block;color:#a2a8b3;font-size:15px;margin-top:10px}}
.st{{display:grid;grid-template-columns:repeat(6,1fr);gap:14px}}img{{display:block;width:100%;border-radius:18px}}ul{{padding-left:20px;margin:0}}li{{margin:0 0 8px}}.sp{{display:flex;gap:22px;align-items:flex-end;flex-wrap:wrap}}.sp div{{text-align:center;font-size:15px;color:#a2a8b3}}.sp i{{display:block;background:#e5383b;border-radius:4px;margin:0 auto 8px}}
code{{font-size:15px;color:#f3f4f6;background:#17191e;padding:2px 7px;border-radius:6px}}footer{{padding:120px 24px 70px;display:flex;justify-content:center}}@media(max-width:760px){{.st{{grid-template-columns:repeat(3,1fr)}}section{{padding-top:72px}}.tg{{gap:0 20px}}.tg>*{{font-size:18px}}}}
</style></head><body>
<div class="hero"><div class="l">{wordmark()}</div><div class="b">{BELL}</div><p>Brand guide</p></div>
<section><h2>Calm strength</h2><p>STRENZ is strength, cut short. No noise and no showing off: a heavy, sure name for an app you open every day.</p><p class="m">The red Z carries it: one solid letter, torn by two cuts.</p>
<h3>Taglines</h3><div class="tg"><div>Quietly strong.</div><div dir="rtl" lang="ar">قوي من غير دوشة.</div><div>Strength, every day.</div><div dir="rtl" lang="ar">كل يوم أقوى.</div><div>Built heavy.</div><div dir="rtl" lang="ar">اتبني على التقيل.</div></div>
<h3>Writing the name</h3><ul><li>In English, always capitals: <b>STRENZ</b>.</li><li>In Arabic sentences: <b lang="ar">سترينز</b>.</li><li>The logo stays in English in both languages.</li><li>Arabic is always Egyptian colloquial, short and friendly. Never formal.</li></ul></section>
<section><h2>Logo</h2><p>Six letters drawn from straight cuts, all slanted 10 degrees. The Z is three slashes and is the only red letter. Every letter has a soft fade, as if one light shines from the top right.</p><div class="g"><figure><div class="p"><div>{wordmark()}</div></div><figcaption>Main version, on dark</figcaption></figure><figure><div class="p lt"><div>{wordmark(BLACK)}</div></div><figcaption>On light</figcaption></figure><figure><div class="p rd"><div>{wordmark("#fff","#fff")}</div></div><figcaption>One colour: white or black only, always flat</figcaption></figure></div>
<h3>Space around it</h3><p class="m">Keep empty space of at least half the letter height on every side. Smallest size: 80 px wide on screen, 18 mm in print.</p><div class="clear"><div>{wordmark()}</div></div></section>
<section><h2>Icon</h2><p>The torn red Z. Use it where the full name won’t fit: the app icon, profile pictures and notifications.</p><div class="ics">{ic(200)}{ic(120)}{ic(60)}{ic(32,True)}{ic(16,True)}</div><p class="m" style="margin-top:22px">Below 50 px, use the small version. Its cuts are wider and the red is flat, so it stays sharp.</p>
<div class="g" style="margin-top:20px"><div class="p"><div style="max-width:110px">{mark()}</div></div><div class="p lt"><div style="max-width:110px">{mark("#000")}</div></div><div class="p rd"><div style="max-width:110px">{mark("#fff")}</div></div></div></section>
<section><h2>Colour</h2><p>Mostly dark. Red is for the logo and the main action. The plate colours come from real gym plates and are for data, not decoration.</p><h3>Base</h3><div class="sws">{''.join(sw(*c) for c in CO)}</div><h3>Plates</h3><div class="sws">{''.join(sw(n,c,k+' kg plate') for n,c,k in PL)}</div><h3>Red button fade</h3><div style="height:110px;border-radius:24px;background:radial-gradient(130% 120% at 100% 0%,#ff6a5a 0%,#e5383b 34%,#7a1418 72%,#2a0a0c 100%)"></div></section>
<section><h2>Type</h2><div class="ty"><div style="font:800 clamp(46px,8vw,84px)/1 BS;transform:skewX(-10deg);transform-origin:0 100%">START LIFT 102.5</div><small>Big Shoulders Display, 800. Big titles and numbers. Slanted 10 degrees for actions.</small></div><div class="ty"><div style="font:700 30px/1.3 DM">Good evening. Go heavy today.</div><div>Based on your sleep, body and training load.</div><small>DM Sans, 400 and 700. Everything you read.</small></div><div class="ty" dir="rtl" lang="ar"><div style="font:700 34px/1.5 AR">يلا نبدأ. تقّل النهارده.</div><div style="font-family:AR">محسوب من نومك وجسمك وحمل التمرين.</div><small dir="ltr" style="text-align:left">IBM Plex Sans Arabic, 400 and 700. All Arabic. Never slanted.</small></div></section>
<section><h2>Spacing</h2><p>Generous and even. Cards have 22 px corners and 18 px inside. 12 px between cards.</p><div class="sp">{''.join(f'<div><i style="width:{z}px;height:{z}px"></i>{z}</div>' for z in (4,8,12,18,24,34,52))}</div></section>
<section><h2>Do and don’t</h2><h3>Do</h3><ul><li>Put the logo on Night, Chalk or STRENZ Red.</li><li>Pair it with the barbell, placed below it.</li><li>Keep screens calm: few colours, short words, lots of space.</li></ul><h3>Don’t</h3><div class="g">{''.join(f'<figure><div class="p"><div style="max-width:210px">{a}</div></div><figcaption>{b}</figcaption></figure>' for a,b in bad)}</div><ul style="margin-top:26px"><li>Don’t draw a mascot or an animal.</li><li>Don’t use any other letter alone. Only the Z can stand by itself.</li></ul></section>
<section><h2>In use</h2><h3>Share cards</h3><div class="g">{I('share-cards/workout-en.png','','Workout card in English')}{I('share-cards/workout-ar.png','','Workout card in Arabic')}{I('share-cards/run.png','','Run card')}</div><h3>Store pictures</h3><p class="m">One short line, one screen, the logo on top. Nothing else.</p><div class="st">{''.join(I(s) for s in st)}</div><h3>Social</h3>{I('social/cover-x-1500x500.png','','Cover')}<div class="g" style="margin-top:22px;max-width:460px;grid-template-columns:1fr 1fr;align-items:start"><figure>{I('social/profile-1080.png','','Profile picture')}<figcaption>Profile picture</figcaption></figure><figure>{I('splash/splash-iphone-1320x2868.png','','Splash screen')}<figcaption>Splash screen</figcaption></figure></div></section>
<section><h2>Files</h2><ul><li><code>logo</code> the full logo and the icon shape, SVG and PNG</li><li><code>icons</code> App Store, Google Play, web, iPhone and Android sizes</li><li><code>splash</code> opening screens</li><li><code>share-cards</code> workout and run examples</li><li><code>store</code> store pictures in English and Arabic</li><li><code>social</code> profile picture and covers</li></ul></section>
<footer><div style="width:110px">{wordmark()}</div></footer></body></html>"""
    w(f'{BR}/index.html',h);print('guide KB',len(h.encode())//1024)
if __name__=='__main__':main();guide()
