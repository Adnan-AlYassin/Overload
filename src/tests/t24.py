# v31: light (ivory) mode on every screen, new Home, Muscles and Sleep pages. WebKit, English and Arabic.
import os, re, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.dont_write_bytecode = True
exec(compile(open(os.path.join(HERE, 't18.py')).read().split('def run(')[0], 't18', 'exec'))
from light import tok
# dark mode is exactly the styles as written: putting the dark values back gives the original text
SRC = os.path.dirname(HERE); raw = ''.join(open(os.path.join(SRC, f), encoding='utf-8').read() for f in ['extra.css', 'theme_a.css', 'v5.css', 'v7.css', 'v9.css'])
out, names = tok(raw); dark = dict(re.findall(r'(--[\w]+):([^;]+);', names.split('[data-th=lt]')[0])); back = re.sub(r'var\((--[btfls][0-9a-f_]+)\)', lambda m: dark.get(m[1], m[0]), out)
ok(back.lower() == raw.lower() and len(dark) > 60, f'dark colours untouched ({len(dark)} names)')
SEED = """()=>{const p=S.lang;S.profile={name:'Adnan',units:'metric',sex:'m',days:3,goals:['strength'],need:8};S.in=true;S.fx1=true;S.demo=false;S.ws=null;S.runs=[{id:901,d:ago(2),km:5.2,sec:1790}];S.sleep=[];S.wl=[];S.jr={};S.jm={};RUN=null;TM=null;D10=null;let i=1;S.lifts=[];[14,7,1].forEach((n,j)=>['Bench','Row','OHP'].forEach(e=>[1,2,3].forEach(()=>S.lifts.push({id:i++,d:ago(n),ex:e,w:60+j*2.5,r:8}))));for(let d=0;d<12;d++)S.jr[ago(d)]=['x'];[7.2,6.9,7.9,8.3,6.1,7.6,6.8,8].forEach((h,d)=>S.sleep.push({d:ago(d),h,bed:'23:4'+d,wake:'07:10'}));const c=document.getElementById('cele');if(c)c.remove();const m=document.getElementById('md');if(m)m.remove();SH=null;save();render()}"""
# every visible word against the solid colour behind it; words on pictures or gradients are left out
CON = """()=>{const P=c=>{const m=c.match(/[\\d.]+/g);return m?m.map(Number).concat(m.length<4?[1]:[]):[0,0,0,0]},L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])},bad=[];
const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){const e=n.parentElement;if(!n.textContent.trim()||e.closest('script,style,[hidden],svg,.gh,.gw,.gwd'))continue;const s=getComputedStyle(e),r=e.getBoundingClientRect();if(!r.width||!r.height||s.visibility==='hidden'||s.webkitTextFillColor==='rgba(0, 0, 0, 0)'||s.color==='rgba(0, 0, 0, 0)')continue;
let q=e,bg=null,op=1;while(q){const t=getComputedStyle(q),b=getComputedStyle(q,'::before');op*=+t.opacity;if(t.backgroundImage!=='none'||(b.content!=='none'&&b.backgroundImage!=='none')){bg='x';break}const c=P(t.backgroundColor);if(c[3]>.9){bg=c;break}if(c[3]>0){bg='x';break}q=q.parentElement}
if(bg==='x'||!bg||op<.6)continue;const a=L(P(s.color)),b=L(bg),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);if(k<2.9&&!e.closest('button:disabled,.nil,.pseg button:not(.on)'))bad.push(n.textContent.trim().slice(0,24)+' '+k.toFixed(1)+' .'+e.className)}return bad}"""
PG = {'home': "", 'train': "SH={k:'start'};render()", 'tlift': "SH={k:'tLift',w:null};render()", 'trun': "SH={k:'tRun'};render()", 'rmode': "SH={k:'rMode'};render()", 'me': "SH={k:'acct'};render()", 'hist': "SH={k:'hist'};render()", 'ins': "SH={k:'ins'};render()", 'day': "SH={k:'day',d:ago(1)};render()",
      'muscles': "SH={k:'body'};render()", 'mu': "SH={k:'mu',m:'Chest'};render()", 'sleep': "SH={k:'slp'};render()", 'plates': "SH={k:'plates',w:100,back:{k:'start'}};render()", 'lift': "startWk('w0');sheet();document.querySelectorAll('.tr2 .tk')[0].click()", 'menu': "startWk('w0');sheet();document.querySelector('[data-xm]').click()", 'settype': "startWk('w0');sheet();document.querySelector('[data-sm]').click()",
      'pr': "celebrate('Bench',90,8,85)", 'pick': "SH={k:'pick'};sheet()", 'exd': "SH={k:'exd',ex:'Bench'};sheet()", 'wprev': "SH={k:'wPrev',id:'w0'};sheet()", 'd10': "S.jr={};d10Open(today)", 'd10s': "S.jr={};d10Open(today);D10.i=8;sheet()", 'jr': "SH={k:'jr'};sheet()", 'run': "S.runs=[];runStart(true)", 'tm': "tmStart()", 'rset': "SH={k:'rset'};sheet()",
      'cyc': "S.profile.sex='f';S.cyc={on:true,len:28,starts:[ago(10),ago(38)]};SH={k:'cyc'};sheet()", 'onb': "S.profile=null;SH={k:'onb'};ob.step=1;render()", 'intro': "S.profile=null;S.in=false;SH={k:'intro'};IN.i=0;render()", 'legal': "SH={k:'legal'};render()", 'qb': "SH={k:'qb'};QB={s:0};render()", 'slog': "slLogModal()", 'login': "SH={k:'login'};render()", 'note': "slNote()"}

def run(p, lang):
    b = p.webkit.launch(); k = lang; ar = lang == 'ar'
    def new(sc):
        c = b.new_context(viewport={'width': 390, 'height': 760}, is_mobile=True, has_touch=True, user_agent=UA, service_workers='block', color_scheme=sc); c.route('**/*', route); g = c.new_page(); g.on('pageerror', lambda e: ERR.append(f'{k}: {e}'))
        g.goto('http://localhost:8765/'); g.evaluate(SEED); g.evaluate("l=>{S.lang=l;save()}", lang); g.reload(); g.wait_for_timeout(400); return c, g
    c, pg = new('light'); E = lambda js, *a: pg.evaluate(js, *a); th = lambda: E("document.documentElement.getAttribute('data-th')"); bg = lambda: E("getComputedStyle(document.body).backgroundColor")
    tap = lambda s: (E("s=>[...document.querySelectorAll(s)].find(x=>!x.closest('.gh,.gw')).click()", s), pg.wait_for_timeout(450))
    # ---- follows the phone, or the choice in Me
    ok(th() == 'lt' and bg() == 'rgb(244, 239, 230)', f'{k}: light phone, ivory app'); ok(E("S.thm") is None, f'{k}: nothing saved until chosen')
    ok(E("document.querySelector('meta[name=theme-color]').content") == '#f4efe6' and E("document.querySelector('meta[name$=status-bar-style]').content") == 'default', f'{k}: status bar words readable in light')
    pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(200); ok(th() == 'dk' and bg() == 'rgb(14, 15, 18)', f'{k}: phone turns dark, app follows'); pg.emulate_media(color_scheme='light'); pg.wait_for_timeout(200)
    tap('[data-tab=me]'); tap('[data-thm=dark]'); ok(th() == 'dk' and E("S.thm") == 'dark' and E("SH.k") == 'acct', f'{k}: Dark chosen in Me'); pg.reload(); pg.wait_for_timeout(400); ok(th() == 'dk', f'{k}: choice kept after reopening')
    ok(E("document.querySelector('meta[name$=status-bar-style]').content") == 'black-translucent', f'{k}: dark status bar as before')
    tap('[data-tab=me]'); tap('[data-thm=light]'); pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(200); ok(th() == 'lt', f'{k}: Light stays on a dark phone'); tap('[data-thm=auto]'); ok(th() == 'dk', f'{k}: back to the phone'); pg.emulate_media(color_scheme='light'); pg.wait_for_timeout(200)
    # ---- words readable on every screen
    for n, js in PG.items():
        E(SEED); E('()=>{' + js + '}'); pg.wait_for_timeout(380); x = E(CON); ok(not x, f'{k}: {n} readable in light {x[:5]}'); ok(E("document.documentElement.scrollWidth<=innerWidth"), f'{k}: {n} fits')
    # ---- Home
    E(SEED); pg.wait_for_timeout(1100); y = E("['.hd','.prw','.pmk','.vd2','.slt','.wdb.lft','.wdb.run','.nvt','.bdy'].map(s=>document.querySelector('#m '+s).getBoundingClientRect().top)"); ok(y == sorted(y), f'{k}: Home order')
    ok(E("+$('#pn').textContent===pr().P"), f'{k}: score counts up to Prime'); ok(E("(()=>{const r=document.createRange();r.selectNodeContents($('#pn'));const a=r.getBoundingClientRect(),q=[...document.querySelectorAll('#m .prw .bsv>rect')].slice(-2).map(x=>x.getBoundingClientRect());return a.left>=q[0].right&&a.right<=q[1].left})()"), f'{k}: number sits between the plates')
    ok(E("(()=>{S.sleep.forEach(x=>x.h=9);const o=pr;pr=()=>({...o(),P:100});main();pr=o;return 1})()"), f'{k}: 100 drawn'); pg.wait_for_timeout(1100); ok(E("(()=>{const r=document.createRange();r.selectNodeContents($('#pn'));const a=r.getBoundingClientRect(),q=[...document.querySelectorAll('#m .prw .bsv>rect')].slice(-2).map(x=>x.getBoundingClientRect());return a.left>=q[0].right&&a.right<=q[1].left})()"), f'{k}: 100 also fits')
    E(SEED); t = pg.inner_text('#m'); ok(('ابدأ حديد' if ar else 'START LIFT') in t and ('ابدأ جري' if ar else 'START RUN') in t, f'{k}: two wide buttons')
    tap('.wdb.run'); ok(E("SH.k") == 'rMode', f'{k}: run button'); tap('#sh .x'); ok(E("SH") is None, f'{k}: and back'); tap('.wdb.lft'); ok(E("SH.k") == 'tLift', f'{k}: lift button')
    E("startWk('w0');SH=null;render()"); ok(('كمّل حديد' if ar else 'CONTINUE LIFT') in pg.inner_text('#m'), f'{k}: button says continue'); tap('.wdb.lft'); ok(E("SH.k") == 'ws', f'{k}: opens the workout')
    # ---- Muscles
    E(SEED); tap('.bdy'); ok(E("SH.k") == 'body' and E("document.querySelectorAll('#sh .mli button').length") == 10, f'{k}: Muscles page'); ok(E("(()=>{const v=[...document.querySelectorAll('.mli [data-mz]')].map(b=>fat(b.dataset.mz));return v.every((x,i)=>!i||x<=v[i-1])})()"), f'{k}: sorest first')
    m = E("document.querySelector('.mli [data-mz]').dataset.mz"); tap('.mli [data-mz]'); ok(E("SH.k") == 'mu' and E("SH.m") == m, f'{k}: row opens the muscle'); tap('#sh .x'); ok(E("SH&&SH.k") == 'body', f'{k}: back to Muscles')
    tap('.pgi'); ok(E("document.querySelector('#md.on .mdc')!==null"), f'{k}: info opens'); t = pg.inner_text('#md'); ok(not ar or not re.search(r'[A-Za-z]{3}', t), f'{k}: info translated'); tap('#md .go2'); ok(E("!document.querySelector('#md.on')"), f'{k}: info closes'); tap('.pgb'); ok(E("SH") is None, f'{k}: back to Home')
    # ---- Sleep
    tap('.slt'); ok(E("SH.k") == 'slp', f'{k}: Sleep page'); d = E("document.querySelector('.slt1').getAttribute('stroke-dasharray').split(' ').map(Number)"); ok(abs(d[0] / (2 * 3.14159 * 117) - .9) < .01, f'{k}: ring shows 7.2 of 8'); t = pg.inner_text('#sh'); ok('7.2' in t and '7.3' in t, f'{k}: hours and average')
    ok(E("document.querySelectorAll('.sl7 i').length") == 7 and E("document.querySelector('.sl7 .on')===document.querySelectorAll('.sl7>div')[6]"), f'{k}: seven nights, today last'); ok(not ar or not re.search(r'[A-Za-z]{3}', t), f'{k}: Sleep translated')
    e = E("(()=>{const l=document.querySelector('.sl7 em').getBoundingClientRect().top,b=[...document.querySelectorAll('.sl7 i')].map(x=>x.getBoundingClientRect().top),h=[6,5,4,3,2,1,0].map(i=>S.sleep.find(s=>s.d===ago(i)).h);return b.every((t,i)=>h[i]>=8?t<=l+2:t>=l-2)})()"); ok(e, f'{k}: goal line matches the bars')
    tap('.slgo'); tap('#md [data-sls="1"]'); tap('#md [data-a=slLog]'); ok(E("S.sleep.find(s=>s.d===today).h") == 7.7 and '7.7' in pg.inner_text('.slrc'), f'{k}: edit last night updates the ring')
    E("S.sleep=[];save();render()"); pg.wait_for_timeout(200); ok(E("document.querySelector('.slt1')===null") and '--' in pg.inner_text('.slrc'), f'{k}: empty ring without sleep'); ok(not E(CON), f'{k}: empty Sleep readable')
    # ---- share cards follow the look
    E(DATA); E("()=>{SH=null;render()}"); E(CAP)
    for thm, want in (('light', [244, 239, 230]), ('dark', [14, 15, 18])):
        px = E("""async t=>{S.thm=t;thApply();SC=[];shareRun(S.runs.find(r=>r.id===777));const i=new Image;i.src=SC[0].u;await i.decode();const c=document.createElement('canvas');c.width=c.height=9;const x=c.getContext('2d');x.drawImage(i,0,0);return [...x.getImageData(4,4,1,1).data].slice(0,3)}""", thm); ok(px == want, f'{k}: {thm} run card {px}')
    c.close(); b.close()

if __name__ == '__main__':
    with sync_playwright() as p:
        for l in (sys.argv[1:] or ['en', 'ar']): run(p, l)
    print('\n'.join(x for x in LOG if x.startswith('FAIL'))); print('PASS', sum(x.startswith('PASS') for x in LOG), 'FAIL', sum(x.startswith('FAIL') for x in LOG)); print('page errors', ERR)
