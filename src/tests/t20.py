# v27: swipe from the edge goes back. Real page flow in WebKit with synthetic touches.
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 't19.py')).read().split('\ndef run(')[0], 't19', 'exec'))
SW = """async([x0,y0,x1,y1,o])=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),el=document.elementFromPoint(x0,y0)||document.body;let pd=0;
const f=(t,x,y)=>{const e=new Event(t,{bubbles:true,cancelable:true}),q=[{clientX:x,clientY:y,identifier:1,target:el}];Object.defineProperty(e,'touches',{value:t==='touchend'||t==='touchcancel'?[]:q});Object.defineProperty(e,'changedTouches',{value:q});el.dispatchEvent(e);if(e.defaultPrevented)pd++};
f('touchstart',x0,y0);const n=10;for(let i=1;i<=n;i++){await W(o.ms||12);f('touchmove',x0+(x1-x0)*i/n,y0+(y1-y0)*i/n)}
const h=$('#sh'),mid={x:new DOMMatrix(getComputedStyle(h).transform).m41,m:new DOMMatrix(getComputedStyle($('#m')).transform).m41,snap:document.querySelectorAll('.sheet.gh').length,on:!!(BKW&&BKW.on),pd};if(o.hold)await W(o.hold);if(o.keep)return mid;f(o.end||'touchend',x1,y1);return mid}"""

def run(p, lang, reduce=False):
    b = p.webkit.launch(); k = lang + ('/reduce' if reduce else ''); ar = lang == 'ar'
    ctx = b.new_context(viewport={'width': 390, 'height': 700}, is_mobile=True, has_touch=True, user_agent=UA, service_workers='block', reduced_motion='reduce' if reduce else 'no-preference')
    ctx.route('**/*', route); pg = ctx.new_page(); pg.on('pageerror', lambda e: ERR.append(f'{k}: {e}'))
    E = lambda js, *a: pg.evaluate(js, *a)
    pg.goto('http://localhost:8765/'); E(SEED); E(f"S.lang='{lang}';save()"); pg.reload(); pg.wait_for_timeout(500)
    X = lambda x: 390 - x if ar else x
    def sw(a=6, z=260, y=330, y2=None, **o): return E(SW, [X(a), y, X(z), y if y2 is None else y2, o])
    tap = lambda s: E("s=>{const e=[...document.querySelectorAll(s)].find(x=>!x.closest('.gh,.gw'));e.click()}", s)
    K = lambda: E("SH&&SH.k")
    def clean(n):
        pg.wait_for_timeout(650); ok(E(CLEAN) and E("!BKW&&!NAV.drag&&!$('#sh').style.transform&&!$('#m').style.transform"), f'{k}: {n} leaves nothing behind')
    def at(j): E(j); pg.wait_for_timeout(600)
    # Home: nothing happens
    sw(); ok(E("SH===null"), f'{k}: no swipe on Home')
    # history -> day -> back -> Home, scroll kept
    tap('[data-a=hist]'); pg.wait_for_timeout(600); E("$('#sh').scrollTop=220"); y = E("$('#sh').scrollTop"); tap('.rec[data-hd]'); pg.wait_for_timeout(600)
    r = sw()
    if not reduce: ok(r['on'] and (r['x'] < -150 if ar else r['x'] > 150) and r['snap'] == 1 and r['pd'] >= 8, f'{k}: page follows the finger over the previous page {r}')
    ok(K() == 'hist' and E("$('#sh').scrollTop") == y, f'{k}: day goes back to history at the same scroll'); clean('back to history')
    r = sw(); ok(K() is None, f'{k}: history closes to Home')
    if not reduce: ok(r['m'] != 0 and r['snap'] == 0, f'{k}: Home shows underneath {r}')
    clean('close to Home'); ok(E("$('#sh').hidden&&!$('#tb').hidden"), f'{k}: Home with tab bar')
    # what must not go back
    at("SH={k:'ins'};sheet()"); k0 = K()
    sw(6, 90, ms=30, hold=150); ok(K() == k0, f'{k}: short slow swipe stays'); clean('short swipe')
    sw(6, 40, 200, 480); ok(K() == k0, f'{k}: scrolling up and down stays')
    sw(150, 350); ok(K() == k0, f'{k}: swipe from the middle stays')
    sw(6, 260, end='touchcancel'); ok(K() == k0, f'{k}: interrupted swipe stays'); clean('interrupted swipe')
    sw(6, 90, ms=5); ok(K() is None, f'{k}: quick flick goes back'); clean('flick')
    # every page with a back button lands where the button lands
    PAGES = ["{k:'start'}", "{k:'tLift',w:null}", "{k:'tRun'}", "{k:'rMode'}", "{k:'wPrev',id:'p2'}", "{k:'wks'}", "{k:'body'}", "{k:'mu',m:'Chest'}", "{k:'slp'}", "{k:'acct'}", "{k:'plates',w:null,back:{k:'tLift',w:null}}", "{k:'exd',ex:'Bench Press',back:{k:'hist'}}", "{k:'new'}", "{k:'legal'}"]
    for q in PAGES:
        at(f"SH={{k:'start'}};sheet();SH={q};sheet()"); 
        if not E("!!bkBtn()"): LOG.append(f'NOTE {k}: no back button {q}'); continue
        tap('#sh ' + E("(()=>{const b=bkBtn();return '[data-a=\"'+b.dataset.a+'\"]'})()")); pg.wait_for_timeout(30); want = E("JSON.stringify(SH)")
        at(f"SH={{k:'start'}};sheet();SH={q};sheet()"); sw(); pg.wait_for_timeout(30); got = E("JSON.stringify(SH)")
        ok(got == want, f'{k}: {q} swipe = button {got} {want}')
    clean('all pages')
    # live workout keeps going
    at("SH={k:'wPrev',id:'p2'};sheet()"); tap('.bigst'); pg.wait_for_timeout(600); E("ws().t0=Date.now();save();rest(90)"); t0 = E("ws().t0"); e = E("REST.end")
    sw(); ok(E("SH===null&&S.ws.ex.length===2&&ws().t0===%d&&REST.end===%d" % (t0, e)), f'{k}: workout and rest timer keep running'); clean('leave workout')
    # popup open: swipe does nothing
    at("openWs()"); tap('.xm'); pg.wait_for_timeout(500); sw(); ok(K() == 'ws' and E("!!POP"), f'{k}: no swipe while a menu is open'); at("XM=null;S.ws=null;REST=null;SH=null;render()")
    # editor: unsaved changes are safe, untouched one goes back
    at("SH={k:'wPrev',id:'p2'};sheet()"); tap('[data-we]'); pg.wait_for_timeout(600); sw(); ok(K() == 'wPrev', f'{k}: untouched editor goes back'); clean('editor')
    tap('[data-we]'); pg.wait_for_timeout(600); E("WE.name='X'"); sw(); ok(K() == 'wedit' and E("WE.name") == 'X', f'{k}: unsaved workout is kept'); pg.wait_for_timeout(100)
    m = E("$('#pill').textContent"); ok(('احفظ' in m) == ar and m, f'{k}: says why ({m})')
    # Daily 10 questions keep their own card swipe
    at("WE=null;SH=null;render();d10Open(today)"); ok(K() == 'd10', f'{k}: Daily 10 open'); sw(); ok(K() == 'd10', f'{k}: Daily 10 not closed by a swipe')
    # new page taps work straight after a swipe
    at("D10=null;SH=null;render()"); tap('[data-a=hist]'); pg.wait_for_timeout(500); sw(); tap('[data-a=ins]'); ok(K() is not None, f'{k}: tap right after a swipe works'); clean('tap after swipe')
    b.close()

import sys
with sync_playwright() as p:
    for a in ([tuple(sys.argv[1:2])] if len(sys.argv) > 1 and sys.argv[1] != 'reduce' else [('en', True)] if len(sys.argv) > 1 else [('en',), ('ar',), ('en', True)]): run(p, *a)
ok(not ERR, f'no page errors {ERR[:4]}')
for l in LOG:
    if not l.startswith('PASS'): print(l)
f = sum(1 for l in LOG if l.startswith('FAIL')); print(f'PASS {sum(l.startswith("PASS") for l in LOG)} FAIL {f}')
