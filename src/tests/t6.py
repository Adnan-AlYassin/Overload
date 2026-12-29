from chrome import CHROME, ARGS
import json,base64
from playwright.sync_api import sync_playwright
FC="".join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(http://localhost:8765/_fonts/{n})}}" for f,w,n in [('Big Shoulders Display',700,'big-shoulders-display-latin-700-normal.woff2'),('Big Shoulders Display',800,'big-shoulders-display-latin-800-normal.woff2'),('DM Sans',400,'dm-sans-latin-400-normal.woff2'),('DM Sans',500,'dm-sans-latin-500-normal.woff2'),('DM Sans',700,'dm-sans-latin-700-normal.woff2')])
FC+="".join(f"@font-face{{font-family:'IBM Plex Sans Arabic';font-weight:{w};src:url(http://localhost:8765/_fonts/ar-{w}.woff2)}}" for w in [400,500,600,700])
LOG=[];ERR=[]
def ok(c,m):LOG.append(('PASS ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=ARGS)
    ctx=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2)
    ctx.route('**/*',lambda r:r.fulfill(body=FC,content_type='text/css') if 'fonts.googleapis' in r.request.url else (r.abort() if 'localhost' not in r.request.url else r.continue_()))
    pg=ctx.new_page();pg.on('pageerror',lambda e:ERR.append(str(e)))
    E=lambda js,*a:pg.evaluate(js,*a)
    pg.goto('http://localhost:8765/');E("localStorage.clear()");pg.reload();pg.wait_for_timeout(800)
    ok(E("document.title")=='STRENZ','page title STRENZ')
    ok(E("!!document.querySelector('svg.wlogo .lw')"),'drawn wordmark present')
    pg.screenshot(path='shots/70_welcome_strenz.png')
    E("S.lang='ar';applyDir();render()");pg.wait_for_timeout(300);pg.screenshot(path='shots/71_welcome_strenz_ar.png')
    ok(E("document.querySelector('svg.wlogo').getAttribute('aria-label')")=='STRENZ','wordmark untouched by translation')
    E("S.lang='en';S.in=true;S.profile={name:'A',units:'metric',goals:['strength'],days:3,need:8};save();applyDir();SH=null;render()")
    t=E("document.body.innerText");ok('Overload' not in t,'no Overload on Today')
    for k in ['acct','legal','jr','ins']:
        E("k=>{SH={k};sheet()}",k);ok('Overload' not in E("$('#sh').innerText"),'no Overload on '+k)
    # old backup with app:'overload' still restores
    E("(()=>{const o=bkData();o.app='overload';bkLoad(JSON.stringify(o))})()");ok(E("!!BK"),'old Overload backup file still accepted');E("BK=null;(()=>{const o=bkData();o.app='aqwa';bkLoad(JSON.stringify(o))})()");ok(E("!!BK"),'old Aqwa backup file still accepted')
    E("BK=null");m=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','site','manifest.webmanifest')));ok(m['name']=='STRENZ' and m['short_name']=='STRENZ','manifest name STRENZ')
    # share card
    E("S.lifts=seed().lifts;startWk(S.wk[0].id);const w=ws(),e=w.ex[0];setDone(e,w.rows[e][0],false);SUM=mkSum(w);shareSum()");pg.wait_for_timeout(1200)
    src=E("(document.querySelector('#cele img')||{}).src||''");ok(src.startswith('data:image/png'),'share card made')
    if src:open('shots/72_share_strenz.png','wb').write(base64.b64decode(src.split(',')[1]))
    b.close()
print('\n'.join(LOG));print('ERRORS',ERR[:5]);print('PASS',sum(x.startswith('PASS') for x in LOG),'FAIL',sum(x.startswith('FAIL') for x in LOG))
