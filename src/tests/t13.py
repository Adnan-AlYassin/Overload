# Rest chime + sound switch, exercise menu + reorder, new-user Lift page + quick builder.
# Runs in WebKit (Safari's engine) at iPhone sizes. Screenshots go to tests/shots/ios/.
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'shots', 'ios'); os.makedirs(OUT, exist_ok=True)
LOG = []; ERR = []
def ok(c, m): LOG.append(('PASS ' if c else 'FAIL ') + m)
SIZES = [('iphone15', 390, 844), ('iphoneSE', 375, 667)]
SHOTS = '--shots' in sys.argv  # full screenshot set; otherwise only checks

def run(p, tag, W, H, lang):
    b = p.webkit.launch()
    ctx = b.new_context(viewport={'width': W, 'height': H}, device_scale_factor=2, is_mobile=True, has_touch=True,
        user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1')
    pg = ctx.new_page(); pg.on('pageerror', lambda e: ERR.append(f'{tag}/{lang}: {e}'))
    E = lambda js, *a: pg.evaluate(js, *a)
    k = f'{tag}_{lang}'
    def shot(n):
        if SHOTS or tag == 'iphone15':
            pg.wait_for_timeout(250); E("(()=>{const p=document.getElementById('pill');if(p)p.style.visibility='hidden'})()"); pg.screenshot(path=os.path.join(OUT, f'{k}_{n}.png')); E("(()=>{const p=document.getElementById('pill');if(p)p.style.visibility=''})()")
    def ovf(where): ok(E("document.documentElement.scrollWidth<=innerWidth+1"), f'{k}: no sideways overflow on {where}')
    pg.goto('http://localhost:8765/'); E("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(500)
    pg.click('[data-a=goIn]')
    if lang == 'ar': pg.click('[data-lang=ar]'); pg.wait_for_timeout(200)
    # ---- sign-up, new user
    pg.click('[data-a=goOb]')
    pg.fill('[data-ob=name]', 'Omar'); E("document.querySelector('[data-ob=name]').dispatchEvent(new Event('input',{bubbles:true}))")
    pg.click('[data-o1="sex|m"]'); pg.click('[data-a=nx]')
    pg.click('[data-om="goals|muscle"]'); pg.click('[data-a=nx]')
    pg.click('[data-o1="days|4"]'); ok('Your plan' not in E("$('#sh').innerText") and 'خطتك' not in E("$('#sh').innerText"), f'{k}: no plan preview in sign-up')
    shot('01_signup_train')
    pg.click('[data-a=nx]'); shot('02_signup_last')
    ok(('Let’s go' if lang == 'en' else 'يلا بينا') in E("$('#sh').innerText"), f'{k}: last sign-up button says Let’s go')
    pg.click('[data-a=nx]'); pg.wait_for_timeout(2300)
    ok(E("S.in&&Array.isArray(S.wk)&&S.wk.length===0"), f'{k}: new user has no preloaded workouts')
    # ---- Lift page, empty
    E("SH={k:'tLift',w:null};sheet()"); pg.wait_for_timeout(200)
    ok(E("!!document.querySelector('.lfc[data-a=wkNew]')&&!document.querySelector('.crn')"), f'{k}: empty Lift shows Create your first workout only')
    ok(E("!!document.querySelector('.qbb[data-a=qb]')"), f'{k}: Don’t know what to train? button')
    ovf('empty Lift'); shot('03_lift_empty')
    # ---- quick builder, with sore chest
    E("S.lifts=[1,2,3,4,5].map(i=>({id:900+i,d:today,ex:'Barbell Bench Press',w:80,r:8}));S.ex['Barbell Bench Press']=['Chest'];S.ex2=S.ex2||{};S.ex2['Barbell Bench Press']=[];save()")
    ok(E("fat('Chest')>=50"), f'{k}: chest is sore for the test')
    pg.click('[data-a=qb]'); shot('04_q1_time'); ovf('question 1')
    pg.click('[data-qbv="t|45"]'); shot('05_q2_level')
    pg.click('[data-qbv="l|Intermediate"]'); shot('06_q3_focus')
    pg.click('[data-qbv="f|Push"]'); pg.wait_for_timeout(200)
    w = E("QB.w")
    ok(E("SH.k")=='qbr' and len(w['ex'])==5 and len(set(w['ex']))==5, f'{k}: 45 min builds 5 different exercises {w["ex"]}')
    ok(sum(w['sets'].values())==18, f'{k}: 45 min = 18 sets')
    kinds = E("QB.w.ex.map(e=>Object.keys(QBS).some(f=>QBS[f].some(s=>s[0]==='C'&&s[1].split('|').concat((s[2]||'').split('|')).includes(e)))?'C':'I')")
    ok(kinds == sorted(kinds), f'{k}: big lifts first {kinds}')
    ok('Chest' in w['skip'] and not any(E("(e)=>(LIB.find(y=>y.n===e)||{m:[]}).m[0]", e)=='Chest' for e in w['ex']), f'{k}: sore chest avoided, noted {w["skip"]}')
    ok(w['rr'][w['ex'][0]]=='8–10', f'{k}: intermediate big lift 8–10 reps')
    ovf('result'); shot('07_result_sore_chest')
    # fresh muscles, beginner 30 min full body
    E("S.lifts=[];save()"); pg.click('[data-a=qbBk]'); pg.click('[data-a=qbBk]'); pg.click('[data-a=qbBk]')
    pg.click('[data-qbv="t|30"]'); pg.click('[data-qbv="l|Beginner"]'); pg.click('[data-qbv="f|Full body"]'); pg.wait_for_timeout(200)
    w = E("QB.w"); ok(len(w['ex'])==4 and sum(w['sets'].values())==12 and not w['skip'], f'{k}: 30 min beginner full body = 4 × 3, nothing skipped {w["ex"]}')
    ok(w['rr'][w['ex'][0]]=='10–12', f'{k}: beginner big lift 10–12 reps')
    pg.click('[data-a=qbBk]'); pg.click('[data-a=qbBk]'); pg.click('[data-a=qbBk]')
    pg.click('[data-qbv="t|60"]'); pg.click('[data-qbv="l|Advanced"]'); pg.click('[data-qbv="f|Upper"]'); pg.wait_for_timeout(200)
    w = E("QB.w"); ok(len(w['ex'])==6 and sum(w['sets'].values())==24, f'{k}: 60 min advanced upper = 6 × 4 {w["ex"]}')
    shot('08_result_upper')
    # save as workout
    pg.click('[data-a=qbSave]'); pg.wait_for_timeout(200)
    ok(E("S.wk.length===1&&SH.k==='wPrev'"), f'{k}: Save as workout adds it'); shot('09_saved_preview')
    E("SH={k:'tLift',w:null};sheet()"); pg.wait_for_timeout(200)
    ok(E("!!document.querySelector('.crn')&&!document.querySelector('.lfc')&&!!document.querySelector('.qbl')"), f'{k}: with a workout, Lift shows Create new + again')
    ovf('Lift with workouts'); shot('10_lift_with_workout')
    # ---- start it, exercise menu
    pg.click('.wkc[data-wp]'); pg.click('.bigst'); pg.wait_for_timeout(300)
    ex = E("ws().ex"); ok(len(ex)==6, f'{k}: workout started with 6 exercises')
    ok(E("(()=>{const e=ws().ex[0];return phOf(e,0).r})()")==6, f'{k}: first-time reps target follows level (6)')
    pg.click(f'[data-xm="{ex[0]}"]'); pg.wait_for_timeout(150)
    labels = E("[...document.querySelectorAll('.xmn .xmb .chip')].map(b=>b.dataset.me?'edit':b.dataset.sw?'replace':b.dataset.ro?'reorder':b.dataset.lk?'superset':b.dataset.xrm?'remove':b.dataset.pl?'plates':b.dataset.xd?'stats':'?')")
    ok(labels == ['edit','replace','reorder','superset','remove'], f'{k}: menu = {labels}')
    ok(E("!document.querySelector('.xmn').innerText.includes('Plates per side')"), f'{k}: no plates line')
    ovf('menu'); shot('11_menu')
    # superset ex0+ex1, then move ex4 to the top
    pg.click(f'[data-lk="{ex[0]}"]')
    pg.click(f'[data-xm="{ex[4]}"]'); pg.click(f'[data-ro="{ex[4]}"]'); pg.wait_for_timeout(150)
    ok(E("document.querySelectorAll('.rob').length")==5, f'{k}: reorder shows 5 blocks (superset counts as one)')
    ok(E("document.querySelectorAll('.rog').length")==4, f'{k}: 4 places to move to')
    ovf('reorder'); shot('12_reorder')
    pg.click('.rog[data-rto="0"]'); pg.wait_for_timeout(150)
    ok(E("ws().ex")==[ex[4],ex[0],ex[1],ex[2],ex[3],ex[5]], f'{k}: moved to top')
    ok(E("JSON.stringify(ws().lk)")==f'{{"{ex[0]}":true}}', f'{k}: superset still {ex[0]} + {ex[1]}')
    # move the superset to the end
    pg.click(f'[data-xm="{ex[1]}"]'); pg.click(f'[data-ro="{ex[1]}"]'); pg.wait_for_timeout(150)
    ok('Move this superset' in E("$('.xro').innerText") or 'انقل السوبر سِت ده' in E("$('.xro').innerText"), f'{k}: says superset will move')
    shot('13_reorder_superset')
    pg.click('.rog[data-rto="5"]'); pg.wait_for_timeout(150)
    ok(E("ws().ex")==[ex[4],ex[2],ex[3],ex[5],ex[0],ex[1]] and E("JSON.stringify(ws().lk)")==f'{{"{ex[0]}":true}}', f'{k}: superset moved to end together')
    ok(E("document.querySelectorAll('.xc2.sp').length")==1, f'{k}: one superset card shown')
    # ---- rest timer chime
    E("window._bp=0;const ob=beep;beep=function(){window._bp++;return ob()};0")
    E("rest(60);REST.end=Date.now()-10"); pg.wait_for_timeout(500)
    ok(E("REST===null&&window._bp===1"), f'{k}: chime plays when rest ends')
    ok(E("RWL===null"), f'{k}: screen-awake released after rest')
    # ---- sound switch
    E("SH={k:'acct'};sheet()"); pg.wait_for_timeout(150)
    ok(E("!!document.querySelector('[data-snd=\"1\"].on')"), f'{k}: sound is On by default')
    el = pg.locator('[data-snd="0"]'); el.scroll_into_view_if_needed(); shot('14_settings_sound')
    pg.click('[data-snd="0"]'); ok(E("S.snd===false"), f'{k}: sound can be turned off')
    E("window._ac=0;const o2=AC&&AC.createOscillator.bind(AC);if(AC)AC.createOscillator=function(){window._ac++;return o2()};0")
    E("rest(60);REST.end=Date.now()-10"); pg.wait_for_timeout(500)
    ok(E("window._ac===0"), f'{k}: no sound when switched off')
    ovf('settings')
    b.close()

with sync_playwright() as p:
    for tag, W, H in SIZES:
        for lang in ['en', 'ar']:
            run(p, tag, W, H, lang)
print('\n'.join(LOG)); print('ERRORS', ERR[:20])
print('PASS', sum(l.startswith('PASS') for l in LOG), 'FAIL', sum(l.startswith('FAIL') for l in LOG))
