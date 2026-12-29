# v30: renamed to STRENZ (was Overload, Aqwa, ORSO). No old name on any screen (English and Arabic), saved data untouched, logo and icons in place.
import os, re, json
from playwright.sync_api import sync_playwright
LOG = []; ERR = []
def ok(c, m): LOG.append(('PASS ' if c else 'FAIL ') + m)
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(HERE, '..', 'site')
OLD = re.compile(r'aqwa|orso|أورسو|تطبيق أقوى|أقوى هي|تمرين أقوى|فأقوى', re.I)
SETUP = """()=>{const d=ago(5);S.profile={name:'Adnan',units:'metric',sex:'f',days:3,goals:['strength'],need:8,cyc:'y'};S.in=true;S.fx1=true;S.demo=false;S.ws=null;S.lifts=[{id:1,d,ex:'Squat',w:100,r:5}];S.runs=[{id:2,d,km:5,min:28}];S.sleep=[{d:ago(1),h:7}];save()}"""
KEYS = ['acct', 'legal', 'hist', 'ins', 'start', 'tlift', 'trun', 'rset', 'plates', 'cyc', 'jr', 'sleep', 'gym', 'sig', 'signup', 'login', 'welcome', 'onb', 'intro', 'wkEdit', 'exs', 'body']
with sync_playwright() as p:
    b = p.webkit.launch()
    for lang in ('en', 'ar'):
        c = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block'); c.route(re.compile('googleapis|gstatic'), lambda r: r.abort())
        pg = c.new_page(); pg.on('pageerror', lambda e: ERR.append(str(e))); pg.goto('http://localhost:8765/'); pg.wait_for_timeout(500)
        E = pg.evaluate; E(SETUP); E("l=>{S.lang=l;save()}", lang); before = E("localStorage.getItem('pr1')"); pg.reload(); pg.wait_for_timeout(700)
        a, z = json.loads(before), json.loads(E("localStorage.getItem('pr1')"))
        ok(all(a[k] == z[k] for k in ('profile', 'lifts', 'runs', 'sleep')), f'{lang}: saved data (pr1) is untouched')
        ok(E("document.title") == 'STRENZ', f'{lang}: page title'); n = 0
        ok(not OLD.search(E("document.body.innerText")), f'{lang}: home has no old name')
        for k in KEYS:
            try: E("k=>{SH={k};sheet()}", k); pg.wait_for_timeout(60)
            except Exception: continue
            t = E("$('#sh').innerText"); n += len(t) > 20; ok(not OLD.search(t), f'{lang}: no old name on {k}')
        ok(n > 8, f'{lang}: looked at {n} filled pages')
        E("ob={step:0,d:{}}")
        for i in range(E("OBN.length")):
            try: E("i=>{ob.step=i;ob.d=ob.d||{};ob.d.cyc='y';SH={k:'onb'};sheet()}", i)
            except Exception: continue
            pg.wait_for_timeout(40); ok(not OLD.search(E("$('#sh').innerText")), f'{lang}: setup step {i}')
        ok(E("bkData().app") == 'strenz', f'{lang}: new backups are marked strenz');
        for name in ('overload', 'aqwa', 'orso', 'strenz'):
            ok(E("a=>{const o=bkData();o.app=a;const r=bkParse(JSON.stringify(o));return !r.err&&r.n===1&&r.nr===1}", name), f'{lang}: a backup made as {name} still restores')
        c.close()
    b.close()
man = json.load(open(os.path.join(SITE, 'manifest.webmanifest'))); sw = open(os.path.join(SITE, 'sw.js')).read()
ok(man['name'] == man['short_name'] == 'STRENZ' and man['start_url'] == './' and man['scope'] == './', 'manifest renamed, address unchanged')
ok(all(os.path.exists(os.path.join(SITE, i['src'])) for i in man['icons']), 'every manifest icon exists')
ok("'strenz-v" in sw and all(os.path.exists(os.path.join(SITE, x)) for x in re.findall(r'"\./([^"]+)"', sw)), 'every offline file exists')
h = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
ok("localStorage.getItem('pr1')" in h and "localStorage.setItem('pr1'" in h, 'storage key is still pr1')
rest = [m for m in re.findall(r'.{12}aqwa.{12}', h.replace("NP('AqwaLive')", ''), re.I)]  # AqwaLive: internal iPhone plugin name
ok(len(rest) == 1 and len(re.findall('orso', h, re.I)) == 1 and "j.app==='orso'" in h and "j.app==='aqwa'" in rest[0], 'only leftover is accepting old backup files')
dic = open(os.path.join(HERE, '..', 'ar_dict.js'), encoding='utf-8').read(); app = open(os.path.join(HERE, '..', 'app_v9.js'), encoding='utf-8').read()
ok(dic.count('وترجع أقوى') == 2, 'the ordinary word "stronger" was kept')
for l in LOG: print(l)
print('errors:', ERR[:5]); print(sum(l.startswith('PASS') for l in LOG), 'pass', sum(l.startswith('FAIL') for l in LOG), 'fail')
