# v26 motion: transitions leave nothing behind, new screens are tappable at once, scroll/timers/GPS/back keep working, Reduce Motion.
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 't18.py')).read().split('def run(')[0], 't18', 'exec'))
SEED = DATA[:-len("save()}")] + """S.wk=[{id:'p1',name:'Push Day',ex:['Bench Press','Overhead Press'],sets:{}},{id:'p2',name:'Pull Day',ex:['Barbell Row','Lat Pulldown'],sets:{}}];for(let i=12;i<60;i+=2)S.runs.push({id:2000+i,d:ago(i),km:3,min:20});save()}"""
CLEAN = "()=>!document.querySelector('.gh,.gw,.gwd')&&!NAV.an.length&&getComputedStyle($('#sh')).opacity==='1'&&getComputedStyle($('#sh')).transform==='none'&&getComputedStyle($('#m')).transform==='none'"
PROPS = """()=>{const bad=new Set();document.getAnimations().forEach(a=>{if(a.animationName||a.transitionProperty||!a.effect)return;a.effect.getKeyframes().forEach(k=>Object.keys(k).forEach(x=>{if(!['offset','computedOffset','easing','composite','transform','opacity'].includes(x))bad.add(x)}));const t=a.effect.getComputedTiming();if(t.endTime>420)bad.add('long '+t.endTime)});return [...bad]}"""

def run(p, lang, reduce=False):
    b = p.webkit.launch(); k = lang + ('/reduce' if reduce else '')
    ctx = b.new_context(viewport={'width': 390, 'height': 700}, is_mobile=True, has_touch=True, user_agent=UA, service_workers='block', reduced_motion='reduce' if reduce else 'no-preference')
    ctx.route('**/*', route); pg = ctx.new_page(); pg.on('pageerror', lambda e: ERR.append(f'{k}: {e}'))
    E = lambda js, *a: pg.evaluate(js, *a)
    pg.goto('http://localhost:8765/'); E(SEED); E(f"S.lang='{lang}';save()"); pg.reload(); pg.wait_for_timeout(600)
    tap = lambda s: E("s=>{const e=[...document.querySelectorAll(s)].find(x=>!x.closest('.gh,.gw'));e.click()}", s)
    first = lambda: E("()=>{const a=NAV.an[0],x=a&&a.effect.getKeyframes();return x?x.map(q=>q.transform||'o'+q.opacity):[]}")
    def settle(n): pg.wait_for_timeout(600); ok(E(CLEAN), f'{k}: {n} leaves nothing behind')
    tap('[data-a=hist]'); pg.wait_for_timeout(20); x = first()
    if reduce: ok(all(q.startswith('o') for q in x) and x, f'{k}: only a fade {x}')
    else: ok(x and ('-100%' in x[0]) == (lang == 'ar') and '100%' in x[0], f'{k}: page slides in from the right side {x}')
    ok(E(PROPS) == [], f'{k}: only transform/opacity, short {E(PROPS)}'); settle('open page')
    E("$('#sh').scrollTop=260"); y = E("$('#sh').scrollTop"); d = E("[...document.querySelectorAll('.rec[data-hd]')].at(-1).dataset.hd"); tap(f'.rec[data-hd="{d}"]')
    ok(E("$('#sh').scrollTop") == 0, f'{k}: new page starts at the top'); settle('open day')
    tap('.in>button.x'); ok(y > 100 and E("$('#sh').scrollTop") == y, f'{k}: back returns to the same scroll position'); pg.wait_for_timeout(20)
    if not reduce: x = first(); ok('100%' in x[1] and ('-100%' in x[1]) == (lang == 'ar'), f'{k}: back slides out the other way {x}')
    settle('back'); tap('.in>button.x'); settle('close'); ok(E("$('#sh').hidden"), f'{k}: closed to Home')
    # tabs
    tap('[data-tab=train]'); pg.wait_for_timeout(20); ok(all(q.startswith('o') for q in first()), f'{k}: tab switch is a fade'); settle('tab')
    # Lift flow, tapped as fast as possible: each screen must accept taps straight away
    tap('[data-a=tLift]'); tap('[data-wp=p2]'); ok(E("SH.k") == 'wPrev', f'{k}: list tappable at once'); pg.wait_for_timeout(60)
    hit = E("()=>{const r=$('#sh .bigst').getBoundingClientRect(),e=document.elementFromPoint(r.left+30,r.top+20);return !!(e&&e.closest('#sh .bigst'))}"); ok(hit, f'{k}: START can be tapped mid-animation')
    tap('.bigst'); ok(E("SH.k==='ws'&&ws().ex.length===2"), f'{k}: workout started once with its exercises'); settle('fast Lift flow')
    ok(E("NAV.st.map(navK).join()") == 'start,tLift,wPrev,ws', f'{k}: back order kept')
    # live workout: timers keep running through popups and pages
    r0 = E("()=>{const e=ws().ex[0],r=ws().rows[e][0];return e+'|'+r.id}"); tap(f'[data-ck="{r0}"]'); pg.wait_for_timeout(1200); E("rest(90);sheet()"); t0 = E("ws().t0"); r1_ = E("JSON.stringify(REST)")
    tap('.xm'); pg.wait_for_timeout(700); ok(E("document.querySelectorAll('.ps .xmn').length") == 1 and not E("!!$('#sh .xmn')"), f'{k}: exercise menu is a bottom sheet')
    ok(E("()=>{const r=$('.psc').getBoundingClientRect();return Math.abs(r.bottom-innerHeight)<1&&r.width<=innerWidth}"), f'{k}: sheet sits at the bottom')
    tap('.ps [data-sw]'); pg.wait_for_timeout(20); ok(E("SH.k") == 'swap', f'{k}: menu action opens its page'); settle('menu → page'); ok(not E("!!$('.ps')"), f'{k}: menu gone'); pg.wait_for_timeout(500)
    a = E("wEl(ws())"); tap('.in>button.x'); settle('back to workout'); pg.wait_for_timeout(1300)
    ok(E("ws().t0") == t0 and E("JSON.stringify(REST)") == r1_ and E("wEl(ws())") > a, f'{k}: workout and rest timers untouched')
    ok(E("[...document.querySelectorAll('#wt')].length===1&&[0,1,2].some(d=>$('#wt').textContent===fmt(Math.max(0,wEl(ws())-d)))"), f'{k}: clock on screen is live')
    tap('[data-a=wStop]'); pg.wait_for_timeout(400); ok(E("!!$('.ps .wsp')"), f'{k}: stop asks in a bottom sheet'); pg.mouse.click(195, 60); pg.wait_for_timeout(450); ok(E("!$('.ps')&&WSTOP===0&&ws().ex.length===2"), f'{k}: tap outside closes it and keeps the workout')
    tap('[data-a=close]'); settle('minimise workout'); ok(E("S.ws.ex.length") == 2, f'{k}: workout still in progress')
    # GPS run screen
    E("S.ws=null;save();SH={k:'rMode'};sheet()"); settle('run mode'); E("SH={k:'rset'};sheet()"); E("runStart(true)"); settle('run start'); pg.wait_for_timeout(1500)
    e0 = E("RUN.el"); tap('[data-a=rPause]'); ok(E("RUN.paused"), f'{k}: run pause works'); tap('[data-a=rPause]'); pg.wait_for_timeout(1500); ok(E("RUN.el") > e0 and E("RUN.state") == 'live', f'{k}: run clock keeps counting')
    E("clearInterval(RUN.tick);clearInterval(RUN.tm);RUN=null;SH=null;render()"); settle('leave run')
    # hammering screens
    for s in ['[data-a=ins]', '.in>button.x', '[data-a=hist]', '.in>button.x', '[data-tab=me]', '[data-tab=train]', '[data-tab=today]', '[data-a=body]', '[data-tab=today]']: tap(s); pg.wait_for_timeout(35)
    settle('rapid tapping'); ok(E("SH===null&&$('#sh').hidden&&!$('#tb').hidden"), f'{k}: ends on Home with the tab bar')
    # the workout editor has its own exercise menu
    E("SH={k:'wPrev',id:'p2'};sheet()"); settle('workout page'); tap('[data-we]'); settle('editor'); ok(E("SH.k") == 'wedit', f'{k}: editor open')
    tap('[data-wx="0"]'); pg.wait_for_timeout(420); ok(E("!!$('.ps .xmn')&&$('.ps .pst').textContent===WE.ex[0]"), f'{k}: editor menu is a bottom sheet with its name')
    if not reduce: pg.screenshot(path=f'shots/v26_editor_{lang}.png')
    pg.mouse.click(195, 60); pg.wait_for_timeout(450); ok(E("!$('.ps')&&WX===null&&SH.k==='wedit'"), f'{k}: tap outside closes the editor menu')
    E("WE=null;SH=null;render()"); settle('leave editor')
    # sleep popup
    tap('.slt'); pg.wait_for_timeout(400)
    if E("!!$('#md')"): pg.mouse.click(195, 40); pg.wait_for_timeout(450); ok(not E("!!$('.md')"), f'{k}: sleep popup closes from outside')
    b.close()

with sync_playwright() as p:
    for a in [('en',), ('ar',), ('en', True)]: run(p, *a)
ok(not ERR, f'no page errors {ERR[:4]}')
for l in LOG:
    if l.startswith('FAIL'): print(l)
f = sum(1 for l in LOG if l.startswith('FAIL')); print(f'PASS {len(LOG)-f} FAIL {f}')
