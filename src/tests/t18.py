# v25: clean welcome, intro screens, restore on the name screen, share a past workout or run.
# Runs in WebKit (Safari's engine) at iPhone sizes. Screenshots go to tests/shots/v25/.
import os, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'shots', 'v25'); os.makedirs(OUT, exist_ok=True)
LOG = []; ERR = []
def ok(c, m): LOG.append(('PASS ' if c else 'FAIL ') + m)
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
CAP = """()=>{window.SC=[];shareCanvas=(c,fn,t)=>SC.push({fn,t,w:c.width,h:c.height,u:c.toDataURL('image/png')})}"""
DATA = """()=>{const d=ago(5),w=ago(9);S.profile={name:'Adnan',units:'metric',sex:'m',days:3,goals:['strength'],need:8};S.in=true;S.fx1=true;S.demo=false;S.ws=null;S.lifts=[];S.runs=[];S.sleep=[];S.wu=[];S.tr=[];S.hxr=[];
let id=1;const ids=[];[['Bench Press',[[80,8],[85,6],[85,5],[80,7]],1],['Barbell Row',[[70,8],[70,8],[70,7]]],['Overhead Press',[[45,8],[45,7],[45,6]]],['Lat Pulldown',[[60,10],[60,10]]]].forEach(([e,s,pr])=>s.forEach((q,i)=>{S.lifts.push({id:id,d,ex:e,w:q[0],r:q[1],pr:!!pr&&i===1});ids.push(id++)}));
S.wl=[{id:'a',d,name:'Push Pull',min:52,ids}];
const rt=[];for(let i=0;i<=80;i++){const a=i/80*5.6;rt.push([31.2+.006*Math.sin(a)+.0012*Math.sin(3*a),29.92+.009*Math.cos(a)])}
S.runs.push({id:777,d,km:5.214,min:28,sec:1671,route:rt,splits:[]});S.runs.push({id:778,d:w,km:4,min:25});
S.lifts.push({id:900,d:w,ex:'Squat',w:100,r:5});save()}"""

def face(f, w, s, r=''): return f"@font-face{{font-family:'{f}';font-weight:{w};src:url(http://localhost:8765/_fonts/{s}) format('woff2');{r}}}"
FC = ''.join([face('DM Sans', w, f'dm-sans-latin-{w}-normal.woff2') for w in (400, 500, 700)] + [face('Big Shoulders Display', w, f'big-shoulders-display-latin-{w}-normal.woff2') for w in (700, 800)] + [face('IBM Plex Sans Arabic', w, f'ar-{w}.woff2') for w in (400, 500, 600, 700)])
def route(r):
    u = r.request.url
    if 'fonts.googleapis' in u: r.fulfill(body=FC, content_type='text/css')
    elif 'localhost' in u or u.startswith(('data:', 'blob:')): r.continue_()
    else: r.abort()

def fits(pg, sel):
    return pg.evaluate("""s=>[...document.querySelectorAll(s)].every(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.left>=-.5&&r.right<=innerWidth+.5&&r.top>=-.5&&r.bottom<=innerHeight+.5})""", sel)

def run(p, tag, W, H, lang):
    b = p.webkit.launch()
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=True, has_touch=True, user_agent=UA, service_workers='block', locale='ar-EG' if lang == 'ar' else 'en-US')
    ctx.route('**/*', route)
    pg = ctx.new_page(); k = f'{tag}_{lang}'; pg.on('pageerror', lambda e: ERR.append(f'{k}: {e}'))
    E = lambda js, *a: pg.evaluate(js, *a)
    shot = lambda n: pg.screenshot(path=os.path.join(OUT, f'{n}_{k}.png'))
    pg.goto('http://localhost:8765/'); pg.wait_for_timeout(1500)
    ar = lang == 'ar'
    # welcome
    ok(E("LANG()") == lang, f'{k}: new user starts in the phone language')
    ok(E("$('#sh').innerText.trim()") == ('يلا نبدأ' if ar else 'GET STARTED'), f'{k}: welcome text is only the button')
    ok(E("document.querySelectorAll('.wl2 .wlogo,.wl2 .bsv').length") == 2 and fits(pg, '.wlogo,.wlb,.wgo'), f'{k}: logo, bar and button fit')
    ok(E("$('.wlb').getBoundingClientRect().top>$('.wlogo').getBoundingClientRect().bottom"), f'{k}: bar is under the name')
    shot('1_welcome')
    # intro
    pg.click('[data-a=goIn]')
    for i, (mid, wait) in enumerate([(700, 2600), (1000, 2600), (1000, 2600), (1300, 5000)]):
        pg.wait_for_timeout(mid); shot(f'2_intro{i+1}_mid'); pg.wait_for_timeout(wait); shot(f'2_intro{i+1}')
        cur = f'.insl:nth-child({i+1})'
        ok(E("IN.i") == i and fits(pg, f'{cur} h1,{cur} p,{cur} .itv>div,.itn,.ith button'), f'{k}: intro {i+1} on screen, nothing cut')
        ok(E("""c=>{const s=document.querySelector(c),v=s.querySelector('.itv'),h=s.querySelector('h1').getBoundingClientRect().top,e=v.firstElementChild.getBoundingClientRect();return e.bottom<=h+1&&e.height<=v.clientHeight+1}""", cur), f'{k}: intro {i+1} art does not touch the title')
        if ar:
            ok(not E("""c=>{const w=document.createTreeWalker(document.querySelector(c),4);let n,o=[];while(n=w.nextNode())if(/[A-Za-z]{2}/.test(n.nodeValue)&&!n.parentNode.closest('[translate=no]'))o.push(n.nodeValue);return o.filter(x=>!/Prime|GPS/.test(x)).length}""", cur), f'{k}: intro {i+1} fully in Arabic')
        if i < 3: pg.click('[data-a=inN]')
    ok(E("$('.insl:nth-child(4) .inn').textContent") == '12', f'{k}: streak ticks up to 12')
    ok(E("getComputedStyle($('.itk')).visibility") == 'hidden', f'{k}: no Skip on the last screen')
    # swipe back then forward (mirrored in Arabic)
    def swipe(dx):
        x = W / 2; pg.mouse.move(x, H * .35); pg.mouse.down(); pg.mouse.move(x + dx / 2, H * .35); pg.mouse.move(x + dx, H * .35); pg.mouse.up(); pg.wait_for_timeout(550)
    s = -1 if ar else 1
    swipe(140 * s); ok(E("IN.i") == 2, f'{k}: swipe goes back'); swipe(-140 * s); ok(E("IN.i") == 3, f'{k}: swipe goes forward'); swipe(-140 * s); ok(E("IN.i") == 3, f'{k}: swipe stops at the end')
    # language switch keeps the screen
    pg.click('.ith [data-lang]'); ok(E("IN.i") == 3 and E("LANG()") != lang, f'{k}: language switch stays on the same screen'); pg.click('.ith [data-lang]')
    pg.click('[data-a=inN]'); pg.wait_for_timeout(300); ok(E("SH.k") == 'onb' and E("ob.step") == 0, f'{k}: last screen leads to setup')
    pg.click('[data-a=bk]'); ok(E("SH.k") == 'intro', f'{k}: Back returns to the intro'); E("inTo(1)"); pg.click('.itk'); pg.wait_for_timeout(300); ok(E("SH.k") == 'onb', f'{k}: Skip leads to setup')
    # name screen
    shot('3_name')
    ok(E("$('.obrs').getBoundingClientRect().top>=$('[data-a=nx]').getBoundingClientRect().bottom"), f'{k}: restore sits under Continue')
    ok(E("$('#sh').scrollWidth<=innerWidth"), f'{k}: name screen has no sideways scroll')
    pg.set_input_files('#bkf', {'name': 'x.json', 'mimeType': 'application/json', 'buffer': b'{"hello":1}'}); pg.wait_for_timeout(300)
    ok(E("SH.k") == 'onb' and not E("S.in"), f'{k}: wrong file keeps you on setup')
    keep = E("JSON.stringify(S)"); E(DATA); E(f"S.lang='{lang}'"); bk = E("JSON.stringify(bkData())"); E("x=>{S=JSON.parse(x);save()}", keep); pg.reload(); pg.wait_for_timeout(500)
    ok(E("SH.k") == 'welcome', f'{k}: still a new user'); pg.click('[data-a=goIn]'); pg.click('.itk')
    pg.set_input_files('#bkf', {'name': 'b.json', 'mimeType': 'application/json', 'buffer': bk.encode()}); pg.wait_for_function("typeof SH!=='undefined'&&SH===null", timeout=15000); pg.wait_for_timeout(1300)
    ok(E("SH===null&&S.in&&S.profile.name==='Adnan'&&S.lifts.length===13&&S.runs.length===2"), f'{k}: restore goes straight to Home with the data')
    shot('4_home_after_restore')
    # an existing user sees no intro
    before = E("localStorage.getItem('pr1')"); pg.reload(); pg.wait_for_timeout(500); ok(E("SH===null") and json.loads(E("localStorage.getItem('pr1')"))['lifts'] == json.loads(before)['lifts'], f'{k}: existing user opens on Home, data unchanged')
    # share from history
    E(CAP); snap = E("JSON.stringify(S)")
    E("SH={k:'day',d:ago(5),arm:''};sheet()"); pg.wait_for_timeout(400); shot('5_day')
    ok(E("document.querySelectorAll('.dsh').length") == 2 and fits(pg, '.dc:first-of-type .dsh'), f'{k}: Share on the workout and the run')
    ok(E("[...document.querySelectorAll('.dch')].every(h=>{const a=h.querySelector('div').getBoundingClientRect(),b=h.querySelector('.dsh').getBoundingClientRect();return a.right<=b.left+1||b.right<=a.left+1})"), f'{k}: Share does not overlap the title')
    for q in pg.query_selector_all('.dsh'): q.click()
    pg.wait_for_timeout(200); sc = E("SC")
    ok([x['fn'] for x in sc] == ['strenz-workout.png', 'strenz-run.png'], f'{k}: makes the workout card and the run card')
    import base64
    for x in sc: open(os.path.join(OUT, f"6_{x['fn'][:-4]}_{k}.png"), 'wb').write(base64.b64decode(x['u'].split(',')[1]))
    # past workout without a duration, manual run without seconds or route
    g = E("()=>{const g=dayWorkouts(ago(9))[0];const s=daySum(g);sumCard(s);return s}"); ok(g['sec'] == 0 and g['sets'] == 1 and g['ex'][0]['e'] == 'Squat', f'{k}: workout without a duration still makes a card')
    E("SH={k:'day',d:ago(9),arm:''};sheet();dayShare('r778')"); ok(len(E("SC")) == 3, f'{k}: typed-in run still makes a card')
    ok(E("JSON.stringify(S)") == snap, f'{k}: sharing changes no data')
    b.close()

with sync_playwright() as p:
    for tag, W, H in [('iphone15', 390, 844), ('iphone15bars', 390, 664), ('iphoneSE', 375, 553)]:
        for lang in ('en', 'ar'): run(p, tag, W, H, lang)
ok(not ERR, f'no page errors {ERR[:3]}')
for l in LOG:
    if l.startswith('FAIL'): print(l)
f = sum(1 for l in LOG if l.startswith('FAIL')); print(f'PASS {len(LOG)-f} FAIL {f}')
