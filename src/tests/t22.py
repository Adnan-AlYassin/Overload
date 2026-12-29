# v29: soreness from runs and walks, Prime without Body, trained-today lines, live bar, date-only header. WebKit, English and Arabic.
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 't18.py')).read().split('def run(')[0], 't18', 'exec'))
RESET = "()=>{S.profile={name:'Adnan',units:'metric',sex:'m',days:3,goals:['strength'],need:8};S.in=true;S.fx1=true;S.demo=false;S.ws=null;S.lifts=[{id:1,d:ago(60),ex:'Other',w:1,r:1}];S.runs=[];S.sleep=[];S.wl=[];S.jr={};S.jm={};delete S.trk;RUN=null;TM=null;SH=null;save();render()}"
HIT = "([r,reg])=>{const K=S.runs;S.runs=[];if(reg)for(let w=0;w<8;w++)[2,4,6].forEach((x,i)=>S.runs.push({id:w*10+i,d:ago(5+w*7+x),km:[5,5,10][i],sec:[5,5,10][i]*345}));const q={id:9e9,d:today,...r};S.runs.push(q);const o={...runHit(q)};for(const m of MU)o['f'+m]=fat(m);S.runs=K;return o}"

def run(p, lang):
    b = p.webkit.launch(); k = lang; ar = lang == 'ar'
    ctx = b.new_context(viewport={'width': 390, 'height': 760}, is_mobile=True, has_touch=True, user_agent=UA, service_workers='block')
    ctx.route('**/*', route); pg = ctx.new_page(); pg.on('pageerror', lambda e: ERR.append(f'{k}: {e}'))
    E = lambda js, *a: pg.evaluate(js, *a)
    pg.goto('http://localhost:8765/'); E(RESET); E(f"S.lang='{lang}';save()"); pg.reload(); pg.wait_for_timeout(500); E(RESET)
    tap = lambda s: (E("s=>{const e=[...document.querySelectorAll(s)].find(x=>!x.closest('.gh,.gw'));e.click()}", s), pg.wait_for_timeout(450))
    H = lambda reg=False, **r: E(HIT, [r, reg])
    # ---- soreness
    walk = H(km=5, sec=3600, indoor=True); steep = H(km=5, sec=3600, indoor=True, inc=12, climb=600); ten = H(km=10, sec=3600); reg = H(True, km=10, sec=3600)
    ok(all(walk[m] < 8 for m in ('Quads', 'Hamstrings', 'Glutes', 'Calves')), f'{k}: easy flat walk barely registers')
    ok(steep['Glutes'] >= 35 and steep['Calves'] >= 35 and steep['Glutes'] > steep['Quads'], f'{k}: steep walk hits glutes and calves')
    ok(ten['Quads'] >= 35 and ten['Calves'] >= 35, f'{k}: 10 km run clearly registers')
    ok(reg['Calves'] < .7 * ten['Calves'], f'{k}: a regular runner gets less sore from the same run')
    ok(H(km=5, sec=1500)['Quads'] > H(km=5, sec=2000)['Quads'], f'{k}: faster is harder')
    down = H(km=5, sec=1800, dn=300); up = H(km=5, sec=1800, up=300); flat = H(km=5, sec=1800)
    ok(down['Quads'] - flat['Quads'] > 2 * (down['Glutes'] - flat['Glutes']) and down['Quads'] > up['Quads'], f'{k}: downhill hits quads'); ok(up['Glutes'] > down['Glutes'], f'{k}: uphill hits glutes')
    ok(all(ten['f' + m] == 0 for m in ('Chest', 'Back', 'Biceps')), f'{k}: upper body untouched'); ok(H(km=0, sec=100) .get('Quads') is None, f'{k}: empty run is safe')
    f = E("()=>[0,1,2,3,5].map(n=>{S.runs=[{id:1,d:ago(n),km:10,sec:3600}];const v=fat('Calves');S.runs=[];return v})"); ok(f == sorted(f, reverse=True) and f[0] > f[1] > f[3] and f[4] == 0, f'{k}: fades day by day {f}')
    E("()=>{S.runs=[{id:5,d:ago(1),km:5,sec:3600,indoor:true,inc:12,climb:600}];save();SH={k:'mu',m:'Glutes'};render()}"); pg.wait_for_timeout(300); t = pg.inner_text('#sh')
    ok(('مشي على ميل' if ar else 'Incline walk') in t, f'{k}: muscle page names the walk'); ok(('الجري والمشي' if ar else 'Runs and walks') in t, f'{k}: muscle page counts it')
    E("SH={k:'body'};render()"); pg.wait_for_timeout(300); t = pg.inner_text('#sh'); ok(E("document.querySelectorAll('.mli [data-mz]').length") == 10 and E("document.querySelector('.mli [data-mz]').dataset.mz") in ('Glutes', 'Calves', 'Hamstrings'), f'{k}: Muscles page lists all, sorest first'); ok(not ar or not any(w in t for w in ('Fresh', 'Worked', 'Sore', 'Glutes')), f'{k}: no English left on Muscles page')
    if ar:
        E("S.runs=[{id:5,d:today,km:12,sec:4000}];SH={k:'mu',m:'Calves'};render()"); pg.wait_for_timeout(300); t = pg.inner_text('#sh'); ok('fresh' not in t.lower() and 'about' not in t, 'ar: hours to fresh translated on the muscle page')
        E("SH={k:'mu',m:'Calves'};render()"); pg.wait_for_timeout(300); ok('about' not in pg.inner_text('#sh'), 'ar: hours translated on the muscle page')
    # ---- Prime without Body
    E(RESET); E("()=>{for(let i=0;i<10;i++)S.sleep.push({d:ago(i),h:7.5,deep:1.3,hrv:60,rhr:55});S.runs=[4,11,18,25].map((n,i)=>({id:i+1,d:ago(n),km:5,sec:1800}));save();render()}")
    x = E("pr()"); ok(x['bd'] is None and x['n'] == 2 and x['P'] == int(x['sc'] * .55 + x['ld'] * .45 + .5), f'{k}: Prime is Sleep 55 and Load 45 {x}')
    ok(E("(pr().sc!==null&&pr().ld!==null&&pr().bd==null)"), f'{k}: two signals without a tracker'); ok(E("!document.querySelector('.prm .hn2')"), f'{k}: no missing-signal note with both')
    E("S.runs=[];S.lifts=[];render()"); t = pg.inner_text('.prm'); ok(('محسوب من 1 من 2' if ar else 'Based on 1 of 2') in t, f'{k}: counts 1 of 2 signals')
    E("S.trk=1;render()"); ok(E("pr().bd") is not None and E("SIGN()") == 3, f'{k}: Body comes back with a tracker'); ok('3' in pg.inner_text('.prm .hn2'), f'{k}: of 3 with a tracker')
    # ---- trained-today line
    E(RESET); L = lambda P: E("P=>pLine(P,S.ws)", P); base = [L(v) for v in (90, 75, 60, 40)]
    E("S.runs=[{id:1,d:today,km:1,sec:900,indoor:true}]"); ok(L(75) == base[1], f'{k}: a short stroll is not training')
    E("S.runs=[{id:1,d:ago(1),km:10,sec:3600}]"); ok(L(75) == base[1], f'{k}: yesterday does not count')
    E("S.runs=[{id:1,d:today,km:5,sec:1800}]"); new = [L(v) for v in (90, 75, 60, 40)]; ok(new[0] == new[1] and len(set(new)) == 3 and not set(new) & set(base), f'{k}: three lines after a run'); ok(L(None) == 'Log your sleep to unlock Prime', f'{k}: no Prime yet')
    E("S.runs=[];S.lifts=[{id:2,d:today,ex:'Bench',w:60,r:8}];S.ws={d:today,t0:Date.now(),ex:['Bench'],rows:{Bench:[]}}"); ok(L(75) == base[1], f'{k}: a workout in progress does not count yet'); E("S.ws=null"); ok(L(75) == new[1], f'{k}: a finished lift counts')
    if ar: ok(E("[90,60,40].every(v=>/^[\\u0600-\\u06ff .،]+$/.test(T(pLine(v,null))))"), 'ar: lines are translated')
    # ---- header
    E(RESET); h = pg.inner_text('.hdt'); ok(not any(w in pg.inner_text('.hd') for w in ('Good', 'الخير', 'Adnan')), f'{k}: no greeting'); ok(any(c.isdigit() for c in h) and (any('\u0600' <= c <= '\u06ff' for c in h) == ar), f'{k}: date header {h}')
    g = E("()=>{const a=document.querySelector('.hdt').getBoundingClientRect(),b=document.querySelector('.av').getBoundingClientRect();return [a.left,a.right,b.left,b.right,a.height]}"); ok((g[0] > g[3]) if ar else (g[1] < g[2]), f'{k}: date and Me button on the correct sides'); ok(g[4] < 45, f'{k}: one line')
    # ---- live bar: outdoor
    bar = lambda: E("()=>{const b=document.querySelector('#lvb');return b&&!b.hidden?b.innerText.replace(/\\s+/g,' ').trim():''}")
    ok(bar() == '', f'{k}: no bar at rest'); E("runStart(true)"); pg.wait_for_timeout(2300); ok(bar() == '', f'{k}: no bar on the run page')
    tap('#sh .x[data-a=close]'); ok(E("SH===null&&RUN.state==='live'"), f'{k}: leaving does not end the run'); d0, e0 = E("[RUN.dist,RUN.el]"); ok(('جري' if ar else 'Run') in bar(), f'{k}: bar shows the run: {bar()}')
    pg.wait_for_timeout(1500); ok(E("RUN.el") > e0 and E("RUN.dist") > d0, f'{k}: clock and distance keep going')
    r = E("()=>{const b=document.querySelector('#lvb').getBoundingClientRect(),h=document.querySelector('.hd').getBoundingClientRect();return [b.top,b.bottom,h.top]}"); ok(r[0] == 0 and r[2] >= r[1], f'{k}: bar does not cover Home')
    for s in ('ins', 'hist', 'body', 'acct', 'tLift'):
        E(f"SH={{k:'{s}'}};sheet()"); pg.wait_for_timeout(450); r = E("()=>[document.querySelector('#lvb').getBoundingClientRect().bottom,document.querySelector('#sh .in').firstElementChild.getBoundingClientRect().top]"); ok(r[1] >= r[0] and bar(), f'{k}: bar above {s}')
    n = E("RUN.splits.length"); E("RUN.dist=UD()-1"); pg.wait_for_timeout(3500); ok(E("RUN.splits.length") > n and E("SH.k") == 'tLift', f'{k}: a split is taken without leaving the page')
    E("window._r=RUN;SH={k:'tRun'};sheet()"); tap('#sh [data-a=rGo]'); ok(E("SH.k==='run'&&RUN===window._r"), f'{k}: starting a run opens the live one')
    tap('#sh [data-a=close]'); tap('#lvb button'); ok(E("SH.k") == 'run', f'{k}: tapping the bar goes back'); E("RUN.paused=true;SH=null;render()"); pg.wait_for_timeout(550); ok(E("!!document.querySelector('#lvb .pz')"), f'{k}: paused look')
    E("RUN.paused=false;RUN.dist=1500;runFinish()"); pg.wait_for_timeout(600); ok(bar() == '' and E("S.runs.length") == 1, f'{k}: bar gone after Finish'); E("RUN=null;SH=null;render()")
    # treadmill
    E("tmStart();TM.kmh=5;tmGo()"); pg.wait_for_timeout(900); tap('#sh .x[data-a=close]'); E("TM.el=100;TM.dist=139;TM.lastT=Date.now()"); a = E("TM.dist"); pg.wait_for_timeout(1300); ok(E("TM.dist") > a and ('مشي' if ar else 'Walk') in bar(), f'{k}: treadmill walk goes on: {bar()}')
    # lift at the same time
    E("S.ws={d:today,t0:Date.now()-65000,name:'Push',ex:['Bench'],rows:{Bench:[{id:1,ok:1,w:60,r:8},{id:2,w:60,r:8}]}};save();lvUi()"); ok(E("document.querySelectorAll('#lvb button').length") == 2 and '1/2' in bar(), f'{k}: lift has its own row')
    r = E("()=>{SH=null;render();return [document.querySelector('#lvb').getBoundingClientRect().bottom,document.querySelector('.hd').getBoundingClientRect().top]}"); ok(r[1] >= r[0], f'{k}: two rows do not cover Home {r}')
    tap('#lvb [data-a=ws]'); ok(E("SH.k") == 'ws', f'{k}: lift row opens the workout'); ok(E("document.documentElement.scrollWidth<=innerWidth"), f'{k}: no sideways scroll')
    E("clearInterval(TM.tick);TM=null;S.ws={d:ago(3),past:1,t0:1,ex:['Bench'],rows:{Bench:[]}};SH=null;render()"); ok(bar() == '', f'{k}: logging a past workout shows no bar')
    # elevation: noise ignored, real climb counted
    v = E("()=>{RUN={state:'live',paused:false};for(let i=0;i<600;i++)altFeed(20+Math.sin(i*1.7)*3,8);const a=RUN.al.up+RUN.al.dn;for(let i=0;i<=600;i++)altFeed(20+i/6,8);const u=RUN.al.up;altFeed(9999,80);RUN=null;return [a,u]}"); ok(v[0] == 0 and 85 <= v[1] <= 105, f'{k}: GPS height noise ignored, 100 m climb counted {v}')
    b.close()

with sync_playwright() as p:
    for l in ('en', 'ar'): run(p, l)
ok(not ERR, f'no page errors {ERR}')
for l in LOG:
    if l.startswith('FAIL'): print(l)
f = sum(1 for l in LOG if l.startswith('FAIL')); print(f'PASS {len(LOG)-f} FAIL {f}')
