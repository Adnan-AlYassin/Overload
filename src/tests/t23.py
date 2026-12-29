# Daily 10 reminder in the iPhone app: a fake LocalNotifications plugin records what the phone would be told. WebKit, English and Arabic.
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 't18.py')).read().split('def run(')[0], 't18', 'exec'))
MOCK = """(()=>{const s=window.LNT={perm:'%s',ask:0,q:{},deliv:[],rm:[]};const pr=v=>Promise.resolve(v);window.Capacitor={isNativePlatform:()=>true,Plugins:{LocalNotifications:{checkPermissions:()=>pr({display:s.perm}),requestPermissions:()=>{s.ask++;if(s.perm==='prompt')s.perm=s.next||'granted';return pr({display:s.perm})},cancel:o=>{o.notifications.forEach(n=>delete s.q[n.id]);return pr()},schedule:o=>{o.notifications.forEach(n=>s.q[n.id]={b:n.body,t:n.title,at:+n.schedule.at});return pr()},getDeliveredNotifications:()=>pr({notifications:s.deliv}),removeDeliveredNotifications:o=>{s.rm.push(...o.notifications.map(n=>n.id));return pr()},addListener:(e,f)=>{s.tap=f;return pr()}},AqwaLive:{end:()=>pr(),start:()=>pr(),update:()=>pr(),launchTap:()=>{const id=+(localStorage.lt||0);localStorage.removeItem('lt');return pr({id})}}}}})()"""
SET = "([l,days,td])=>{S.profile={name:'Adnan',units:'metric',sex:'m',days:3,goals:['strength'],need:8};S.in=true;S.fx1=true;S.demo=false;S.lang=l;S.ws=null;S.jr={};S.jm={};delete S.d10r;for(let i=1;i<=days;i++)S.jr[ago(i)]=[];if(td)S.jr[today]=[];SH=null;save();render()}"
Q = "()=>Object.entries(LNT.q).filter(([k])=>k>=7100&&k<=7107).map(([k,v])=>({id:+k,...v,h:new Date(v.at).getHours(),m:new Date(v.at).getMinutes(),day:ymd(new Date(v.at))})).sort((a,b)=>a.at-b.at)"

def run(p, lang):
    ar = lang == 'ar'; k = lang; b = p.webkit.launch()
    def page(perm, hour=14):
        ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, user_agent=UA, service_workers='block'); ctx.route('**/*', route)
        pg = ctx.new_page(); pg.on('pageerror', lambda e: ERR.append(f'{k}: {e}')); pg.add_init_script(MOCK % perm); pg.clock.install(time=f'2026-12-28T{hour:02d}:00:00'); pg.goto('http://localhost:8765/'); return pg
    def go(pg, days, td=0): pg.evaluate(SET, [lang, days, td]); pg.reload(); pg.clock.run_for(4000); pg.wait_for_timeout(200)
    pg = page('granted'); E = pg.evaluate; go(pg, 12); q = E(Q)
    ok(len(q) == 7 and all((x['h'], x['m']) == (21, 0) for x in q) and q[0]['day'] == '2026-12-28', f'{k}: 7 evenings at 9 PM from today')
    ok(('بقالك 12 يوم ورا بعض' if ar else 'Your 12-day streak is waiting') in q[0]['b'], f'{k}: tonight shows the streak: {q[0]["b"]}'); ok(all('12' not in x['b'] for x in q[1:]), f'{k}: later nights do not promise a lost streak')
    ok(('عشر ثواني' if ar else 'Daily 10') == q[0]['t'], f'{k}: title'); ok(not ar or not any(c.isascii() and c.isalpha() for x in q for c in x['b']), f'{k}: no English in Arabic text')
    go(pg, 12, 1); q = E(Q); ok(q[0]['day'] == '2026-12-29' and '13' in q[0]['b'] and len(q) == 7, f'{k}: filled today, so nothing tonight and 13 tomorrow')
    go(pg, 0); q = E(Q); ok(('أسئلة' if ar else '10 quick questions') in q[0]['b'], f'{k}: no streak yet')
    # fill it in while the app is open
    go(pg, 3); ok('3' in E(Q)[0]['b'], f'{k}: 3-day streak'); E("LNT.deliv=[{id:7100},{id:7001}];d10Open(today);d10Save()"); pg.clock.run_for(4000); pg.wait_for_timeout(200); q = E(Q); ok(q[0]['day'] == '2026-12-29', f'{k}: saving cancels tonight'); ok(E("LNT.rm") == [7100], f'{k}: clears the delivered reminder only')
    E("S.jr={};delete S.jr[today];SH=null;render()"); pg.clock.run_for(4000); pg.wait_for_timeout(100); ok(E(Q)[0]['day'] == '2026-12-28', f'{k}: comes back if the day is deleted')
    # Me
    E("SH={k:'acct'};sheet()"); pg.clock.run_for(1000); t = pg.inner_text('#sh'); ok(('تذكير عشر ثواني' if ar else 'Daily 10 reminder') in t, f'{k}: setting in Me'); ok(not ar or 'Every day, only' not in t, f'{k}: setting translated')
    E("()=>{const i=document.querySelector('#drt');i.value='20:30';i.dispatchEvent(new Event('change',{bubbles:true}))}"); pg.wait_for_timeout(200); q = E(Q); ok(all((x['h'], x['m']) == (20, 30) for x in q), f'{k}: new time used'); ok(E("JSON.parse(localStorage.pr1).d10r.t") == '20:30', f'{k}: time saved')
    ok(E("document.documentElement.scrollWidth<=innerWidth"), f'{k}: Me fits'); E("document.querySelector('[data-drm=\"0\"]').click()"); pg.wait_for_timeout(200); ok(E(Q) == [] and not E("!!document.querySelector('#drt')"), f'{k}: off cancels all'); E("document.querySelector('[data-drm=\"1\"]').click()"); pg.wait_for_timeout(200); ok(len(E(Q)) == 7, f'{k}: on again')
    # tapping it
    E("SH=null;render();LNT.tap({notification:{id:7100}})"); ok(E("SH.k") == 'd10', f'{k}: tapping opens the questions'); E("D10=null;SH=null;render();LNT.tap({notification:{id:7001}})"); ok(E("SH===null"), f'{k}: the rest notification does not')
    go(pg, 4); E("localStorage.lt='7100'"); pg.reload(); pg.wait_for_timeout(400); ok(E("SH&&SH.k") == 'd10', f'{k}: opening a closed app from the reminder goes to the questions'); E("D10=null"); pg.reload(); pg.wait_for_timeout(400); ok(E("SH===null"), f'{k}: only once')
    # late evening, no permission
    pg = page('granted', 22); E = pg.evaluate; go(pg, 5); q = E(Q); ok(q[0]['day'] == '2026-12-29' and '5' not in q[0]['b'], f'{k}: after 9 PM it starts tomorrow')
    pg = page('prompt'); E = pg.evaluate; go(pg, 2); ok(E("LNT.ask") == 0 and E(Q) == [], f'{k}: does not ask at launch'); E("d10Open(today);d10Save()"); pg.clock.run_for(5000); pg.wait_for_timeout(200); pg.clock.run_for(3500); pg.wait_for_timeout(100); ok(E("LNT.ask") == 1 and len(E(Q)) == 7, f'{k}: asks after Daily 10 is saved')
    pg = page('denied'); E = pg.evaluate; go(pg, 2); E("SH={k:'acct'};sheet()"); pg.wait_for_timeout(200); ok(E("!!document.querySelector('.drw')") and E(Q) == [], f'{k}: blocked permission is explained')
    b.close()
def web(p):
    b = p.webkit.launch(); ctx = b.new_context(user_agent=UA, service_workers='block'); ctx.route('**/*', route); pg = ctx.new_page(); pg.goto('http://localhost:8765/'); pg.evaluate(SET, ['en', 3, 0]); ok(pg.evaluate("SH={k:'acct'},sheet(),!document.querySelector('[data-drm]')"), 'website: no reminder setting'); b.close()

with sync_playwright() as p:
    for l in ('en', 'ar'): run(p, l)
    web(p)
ok(not ERR, f'no page errors {ERR[:3]}')
for l in LOG:
    if l.startswith('FAIL'): print(l)
f = sum(1 for l in LOG if l.startswith('FAIL')); print(f'PASS {len(LOG)-f} FAIL {f}')
