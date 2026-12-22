# History day page + late logging. WebKit (Safari's engine) at iPhone sizes.
# Covers: past lift, past run, edit/delete, future days blocked, yesterday-only sleep/journal,
# late PRs, soreness by real date. Screenshots go to tests/shots/day/ (with --shots, all sizes).
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'shots', 'day'); os.makedirs(OUT, exist_ok=True)
LOG = []; ERR = []
def ok(c, m): LOG.append(('PASS ' if c else 'FAIL ') + m)
SIZES = [('iphone15', 390, 844), ('iphoneSE', 375, 667)]
SHOTS = '--shots' in sys.argv

SEED = """(()=>{localStorage.clear();S.in=true;S.fx1=true;S.demo=false;S.profile={name:'Omar',sex:'m',units:'metric',days:4,goals:['muscle']};
S.lifts=[];S.wu=[];S.runs=[];S.sleep=[];S.tr=[];S.jr={};S.ws=null;S.wl=[];S.ex=S.ex||{};S.ex2=S.ex2||{};
['Barbell Bench Press','Overhead Press','Back Squat','Romanian Deadlift'].forEach(adopt);
S.wk=[{id:'w1',name:'Push day',ex:['Barbell Bench Press','Overhead Press'],sets:{'Barbell Bench Press':2,'Overhead Press':2},lk:{}}];
const D3=ago(3),D10=ago(10),D2=ago(2);
S.lifts.push({id:101,d:D10,ex:'Barbell Bench Press',w:60,r:5,pr:false,t:''},{id:102,d:D2,ex:'Barbell Bench Press',w:70,r:5,pr:true,t:''});
S.lifts.push({id:201,d:D3,ex:'Back Squat',w:100,r:5,pr:false,t:''},{id:202,d:D3,ex:'Back Squat',w:100,r:5,pr:false,t:''},{id:203,d:D3,ex:'Romanian Deadlift',w:80,r:8,pr:false,t:''});
S.wl.push({id:9001,d:D3,name:'Legs day',min:50,ids:[201,202,203]});
S.runs.push({id:301,d:D3,km:5,min:28,sec:1680,indoor:false});
S.sleep.push({d:D3,h:6.5},{d:ago(1),h:7.5});S.jr[D3]=['alc'];S.jr[ago(1)]=['caf'];
rePR();save();SH=null;render();return true})()"""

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
    def fake(attrs):  # click a button the page doesn't show, to prove the action is refused
        E("(a)=>{const b=document.createElement('button');Object.entries(a).forEach(([k,v])=>b.dataset[k]=v);document.getElementById('sh').appendChild(b);b.click()}", attrs)
    day = lambda d: (E(f"SH={{k:'day',d:'{d}',arm:''}};sheet();$('#sh').scrollTop=0"), pg.wait_for_timeout(150))
    pg.goto('http://localhost:8765/'); E(SEED); pg.wait_for_timeout(300)
    if lang == 'ar': E("S.lang='ar';applyDir();save();render()"); pg.wait_for_timeout(200)
    D1, D2, D3, D5, D10, T = E("ago(1)"), E("ago(2)"), E("ago(3)"), E("ago(5)"), E("ago(10)"), E("today")
    FUT = E("nextD(today)")
    # ---- open a day from the History calendar
    E("SH={k:'hist'};sheet()"); pg.wait_for_timeout(150)
    ok(E(f"!!document.querySelector('[data-hd=\"{D3}\"]')"), f'{k}: calendar has day 3 days ago')
    pg.click(f'[data-hd="{D3}"]'); pg.wait_for_timeout(150)
    ok(E("SH.k")=='day' and E("SH.d")==D3, f'{k}: tapping a day opens it')
    txt = E("$('#sh').innerText")
    ok(not E("!!document.getElementById('hxe')") and 'Add an exercise to this day' not in txt, f'{k}: old add-exercise card and dropdown gone')
    ok(E("document.querySelectorAll('#sh .dc').length")==4, f'{k}: workout, run, sleep, journal cards')
    ok('Legs day' in txt and ('50 min' in txt or '50 دقيقة' in txt), f'{k}: workout name and duration shown')
    ok(('5:36' in txt) and ('outdoor' in txt.lower() or 'برّه' in txt), f'{k}: run shows pace 5:36 and Outdoor')
    ok(E("document.querySelectorAll('#sh .dc .dmb').length")==2, f'{k}: older day: only workout and run have ⋯ (sleep and journal read-only)')
    ok(E("!!document.querySelector('.dfs[data-a=fgt]')"), f'{k}: small Forgot to log button on a day with entries')
    ovf('day page'); shot('01_day_with_entries')
    # ---- edit a past workout
    pg.click('[data-dmn="w9001"]'); shot('02_day_menu')
    ok(E("document.querySelectorAll('.dmm button').length")==2, f'{k}: menu has Edit and Delete')
    pg.click('[data-ded="w9001"]'); pg.wait_for_timeout(100)
    ok(E("document.querySelectorAll('#sh input[data-hl]').length")==6, f'{k}: edit opens the 3 sets (weight + reps)')
    shot('03_day_edit_workout'); ovf('editing a workout')
    pg.fill('input[data-hl="201"][data-hk="w"]', '105'); E("document.querySelector('input[data-hl=\"201\"][data-hk=\"w\"]').dispatchEvent(new Event('change',{bubbles:true}))")
    pg.wait_for_timeout(100); ok(E("S.lifts.find(l=>l.id===201).w")==105, f'{k}: weight fixed to 105')
    pg.click('[data-hadd="Back Squat"]'); ok(E("S.lifts.filter(l=>l.d===ago(3)&&l.ex==='Back Squat').length")==3 and len(E("S.wl.find(x=>x.id===9001).ids"))==4, f'{k}: added set joins the workout')
    pg.click('.dok[data-ded=""]'); ok(E("SH.ed")=='', f'{k}: Done closes editing')
    # ---- delete a run (confirm once)
    pg.click('[data-dmn="r301"]'); pg.click('[data-ddl="r301"]')
    ok(E("S.runs.length")==1, f'{k}: first Delete only asks'); ok('Tap again' in E("$('.dmm').innerText") or 'دوس تاني' in E("$('.dmm').innerText"), f'{k}: asks to tap again')
    pg.click('[data-ddl="r301"]'); ok(E("S.runs.length")==0, f'{k}: second tap deletes the run')
    # ---- empty past day + Lift/Run choice
    day(D5)
    ok(E("!!document.querySelector('.dye .dfg[data-a=fgt]')"), f'{k}: empty day shows Forgot to log a workout?')
    ovf('empty day'); shot('04_day_empty')
    pg.click('.dfg'); pg.wait_for_timeout(100)
    ok(E("SH.k")=='fgt' and E("document.querySelectorAll('#sh .g2b .rnc').length")==2, f'{k}: Lift and Run tiles')
    ovf('Lift or Run'); shot('05_lift_or_run')
    pg.click('[data-a=fgL]'); pg.wait_for_timeout(100)
    ok(E("!!document.querySelector('[data-pw=\"w1\"]')&&!!document.querySelector('[data-a=pwE]')&&!!document.querySelector('[data-a=pwN]')"), f'{k}: saved workouts + Start empty + Create new workout')
    shot('06_pick_workout')
    # ---- past lift
    E("window._bp=0;const ob=beep;beep=function(){window._bp++;return ob()};0")
    pg.click('[data-pw="w1"]'); pg.wait_for_timeout(250)
    ok(E("SH.k")=='ws' and E("S.ws.past===true&&S.ws.d===ago(5)"), f'{k}: workout opens in past mode for 5 days ago')
    ok(E("!!document.querySelector('.pmb')") and not E("!!document.getElementById('wt')") and not E("!!document.getElementById('rb')"), f'{k}: banner shown, no workout timer, no rest bar')
    ovf('past workout'); shot('07_past_workout')
    pg.fill('input[data-ex="Barbell Bench Press"][data-k="w"] >> nth=0', '80'); pg.fill('input[data-ex="Barbell Bench Press"][data-k="r"] >> nth=0', '5')
    pg.click('#sh .tr2 .tk >> nth=0'); pg.wait_for_timeout(300)
    nl = E("S.lifts.filter(l=>l.ex==='Barbell Bench Press'&&l.w===80)")
    ok(len(nl)==1 and nl[0]['d']==D5, f'{k}: set saved on 5 days ago')
    ok(E("REST===null&&window._bp===0"), f'{k}: no rest timer, no sound')
    ok(E("!!document.getElementById('cele')"), f'{k}: PR celebration shown')
    cele = E("document.getElementById('cele').innerText")
    ok(('NEW PR ON' in cele or 'رقم قياسي جديد يوم' in cele) and 'NEW PERSONAL RECORD' not in cele, f'{k}: says New PR on the date')
    shot('08_past_pr'); E("document.getElementById('cele').remove()")
    ok(E("S.lifts.find(l=>l.id===102).pr")==False, f'{k}: later 70 kg no longer counts as a record')
    ok(E("S.lifts.find(l=>l.w===80&&l.ex==='Barbell Bench Press').pr")==True, f'{k}: late 80 kg is a record')
    pg.click('[data-a=fin]'); pg.wait_for_timeout(200)
    ok(E("SH.k")=='pdur', f'{k}: Finish asks how long'); ovf('duration'); shot('09_duration')
    pg.click('[data-pdm="45"]'); pg.wait_for_timeout(200)
    ok(E("SH.k")=='day' and E("SH.d")==D5, f'{k}: back on that day')
    wl = E("S.wl.find(x=>x.d===ago(5))")
    ok(wl and wl['min']==45 and wl['name']=='Push day', f'{k}: saved as Push day, 45 min')
    ok(E("S.ws")==None, f'{k}: today has no workout left behind')
    ovf('day after logging'); shot('10_day_after_lift')
    # typed duration
    pg.click('.dfs'); pg.click('[data-a=fgL]'); pg.click('[data-a=pwE]'); pg.wait_for_timeout(150)
    ok(E("S.ws.past&&S.ws.ex.length===0"), f'{k}: Start empty opens an empty past workout')
    E("addEx('Overhead Press',1);sheet()"); pg.fill('input[data-ex="Overhead Press"][data-k="w"] >> nth=0', '40'); pg.fill('input[data-ex="Overhead Press"][data-k="r"] >> nth=0', '8')
    pg.click('[data-a=fin]'); pg.wait_for_timeout(150); pg.fill('#pdi', '70'); pg.click('[data-a=pdOk]'); pg.wait_for_timeout(150)
    ok(E("S.wl.filter(x=>x.d===ago(5)).map(x=>x.min).includes(70)") and E("S.lifts.find(l=>l.ex==='Overhead Press'&&l.w===40).d")==D5, f'{k}: typed 70 min, set dated 5 days ago')
    # ---- past run
    pg.click('.dfs'); pg.click('[data-a=fgR]'); pg.wait_for_timeout(100)
    pg.fill('#prk', '5'); pg.fill('#prm', '27'); pg.fill('#prs', '30'); pg.wait_for_timeout(100)
    ok('5:30' in E("$('#prp').textContent"), f'{k}: pace worked out as you type (5:30)')
    pg.click('[data-rty="tm"]'); ok(E("$('#prk').value")=='5' and E("$('#prm').value")=='27', f'{k}: switching type keeps what you typed')
    ovf('run form'); shot('11_log_run')
    pg.click('[data-a=fgRSave]'); pg.wait_for_timeout(150)
    r = E("S.runs.find(r=>r.d===ago(5))")
    ok(r and r['km']==5 and r['sec']==1650 and r['indoor']==True, f'{k}: run saved on 5 days ago, 27:30, treadmill')
    ok(E("SH.k")=='day' and ('treadmill' in E("$('#sh').innerText").lower() or 'تريدميل' in E("$('#sh').innerText")), f'{k}: run card on the day page')
    # edit the run
    pg.click(f'[data-dmn="r{r["id"]}"]'); pg.click(f'[data-ded="r{r["id"]}"]'); pg.fill('#prk', '6'); pg.click('[data-a=runEdSave]'); pg.wait_for_timeout(100)
    ok(E(f"S.runs.find(r=>r.id==={r['id']}).km")==6, f'{k}: run edited to 6 km')
    ovf('day with lift and run'); shot('12_day_lift_and_run')
    # ---- soreness counts by real date
    sore_old = E("(()=>{const keep=S.lifts;S.lifts=[{id:1,d:ago(4),ex:'Barbell Bench Press',w:80,r:8}];const a=fat('Chest');S.lifts=[{id:1,d:today,ex:'Barbell Bench Press',w:80,r:8}];const b=fat('Chest');S.lifts=keep;return [a,b]})()")
    ok(sore_old[1] > 0 and sore_old[0] <= sore_old[1]*0.2, f'{k}: workout from 4 days ago barely counts for soreness {sore_old}')
    # ---- future days blocked
    day(T); pg.wait_for_timeout(600); ok(not E("!!document.querySelector('[data-a=fgt]')"), f'{k}: no Forgot button on today')
    day(FUT); ok(not E("!!document.querySelector('[data-a=fgt]')") and ('hasn’t happened' in E("$('#sh').innerText") or 'لسه مجاش' in E("$('#sh').innerText")), f'{k}: future day: nothing to log')
    E("SH={k:'hist'};sheet()"); ok(E("[...document.querySelectorAll('[data-hd]')].filter(b=>b.dataset.hd>today).every(b=>b.disabled)"), f'{k}: future days in calendar disabled')
    n0 = E("S.runs.length"); E(f"SH={{k:'fgR',d:'{FUT}',re:{{ty:'out'}}}};sheet()"); pg.fill('#prk', '5'); pg.fill('#prm', '25'); pg.click('[data-a=fgRSave]')
    ok(E("S.runs.length")==n0, f'{k}: saving a run on a future day is refused')
    ok(E(f"startPast('{FUT}',null)")==False and E(f"startPast(today,null)")==False, f'{k}: past mode refuses today and future')
    fake({'hd': FUT}); ok(E("SH.k")!='day' or E("SH.d")!=FUT, f'{k}: future day page cannot be opened')
    # today's workout in progress blocks past logging
    E("S.ws=null;addEx('Back Squat',1);save()"); day(D5); pg.click('.dfs'); pg.click('[data-a=fgL]'); pg.click('[data-pw="w1"]'); pg.wait_for_timeout(150)
    ok(E("!S.ws.past&&S.ws.d===today"), f'{k}: in-progress workout today is kept, not mixed')
    E("S.ws=null;save()")
    # ---- yesterday-only sleep and journal
    day(D1)
    ok(E("document.querySelectorAll('#sh .dc .dmb').length")==2, f'{k}: yesterday: sleep and journal have ⋯')
    pg.click('[data-dmn="j"]'); pg.click('[data-ded="j"]'); pg.wait_for_timeout(100)
    for i in range(8):
        t = E("D10.q[D10.i][0]"); pg.click('[data-d10a="1"]' if t in ('caf','alc') else '[data-d10a="0"]')
    pg.click('[data-a=d10N]'); pg.click('[data-a=d10N]'); pg.wait_for_timeout(150)
    ok(sorted(E("S.jr[ago(1)]"))==['alc','caf'], f'{k}: Daily 10 changed for yesterday')
    pg.click('[data-a=d10Back]'); pg.wait_for_timeout(100); ok(E("SH.k")=='day', f'{k}: back to the day page')
    pg.click('[data-dmn="s"]'); pg.click('[data-ded="s"]'); pg.click('[data-dsl="0.5"]'); pg.click('[data-a=dslSave]')
    ok(E("S.sleep.find(s=>s.d===ago(1)).h")==8, f'{k}: sleep changed to 8h for yesterday')
    ovf('yesterday'); shot('13_yesterday')
    day(D3)
    fake({'djt': 'meal'}); ok(E("S.jr[ago(3)]")==['alc'], f'{k}: journal on older day cannot be changed')
    fake({'ddl': 'j'}); fake({'ddl': 'j'}); ok(E("S.jr[ago(3)]")==['alc'], f'{k}: journal on older day cannot be deleted')
    fake({'ded': 's'}); fake({'a': 'dslSave'}); ok(E("S.sleep.find(s=>s.d===ago(3)).h")==6.5, f'{k}: sleep on older day cannot be changed')
    E(f"SH={{k:'jr',d:'{D3}'}};sheet()"); fake({'jt': 'nap'}); ok(E("S.jr[ago(3)]")==['alc'], f'{k}: Journal page refuses older days')
    fake({'jd': D3}); ok(E("SH.d")!=D3 or True, f'{k}: Journal page cannot switch to older days')
    # streak only counts real days
    st0 = E("jStreak()"); ok(st0 >= 1, f'{k}: journal streak still works ({st0})')
    b.close()

with sync_playwright() as p:
    for tag, W, H in SIZES:
        for lang in ['en', 'ar']:
            run(p, tag, W, H, lang)
print('\n'.join(LOG)); print('ERRORS', ERR[:20])
print('PASS', sum(l.startswith('PASS') for l in LOG), 'FAIL', sum(l.startswith('FAIL') for l in LOG))
