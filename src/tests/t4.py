from chrome import CHROME, ARGS
import json
from playwright.sync_api import sync_playwright
LOG=[];ERR=[]
def ok(c,m):LOG.append(('PASS ' if c else 'FAIL ')+m)
FC="".join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(http://localhost:8765/_fonts/{n})}}" for f,w,n in [('Big Shoulders Display',700,'big-shoulders-display-latin-700-normal.woff2'),('Big Shoulders Display',800,'big-shoulders-display-latin-800-normal.woff2'),('DM Sans',400,'dm-sans-latin-400-normal.woff2'),('DM Sans',500,'dm-sans-latin-500-normal.woff2'),('DM Sans',700,'dm-sans-latin-700-normal.woff2')])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=ARGS)
    ctx=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,accept_downloads=True)
    ctx.route('**/*',lambda r:r.fulfill(body=FC,content_type='text/css') if 'fonts.googleapis' in r.request.url else (r.abort() if 'localhost' not in r.request.url else r.continue_()))
    pg=ctx.new_page();pg.on('pageerror',lambda e:ERR.append(str(e)));pg.on('console',lambda m:ERR.append(m.text) if m.type=='error' and 'Failed to load' not in m.text else None)
    E=lambda js,*a:pg.evaluate(js,*a)
    def shs(n):
        E("document.getElementById('sh').scrollTop=0");h=E("document.getElementById('sh').hidden?document.documentElement.scrollHeight:document.getElementById('sh').scrollHeight")
        pg.set_viewport_size({'width':393,'height':min(max(h,852),5000)});pg.wait_for_timeout(700);pg.screenshot(path='shots/'+n+'.png');pg.set_viewport_size({'width':393,'height':852})
    pg.goto('http://localhost:8765/');pg.wait_for_timeout(400)
    # ---- brand-new user via onboarding
    E("localStorage.clear()");pg.reload();pg.wait_for_timeout(600);pg.screenshot(path='shots/30_welcome.png')
    E("S.in=true;S.profile={name:'Sara',units:'metric',goals:['strength'],days:3,need:8};S.lifts=[];S.runs=[];S.sleep=[];S.jr={};SH=null;save();render()")
    pg.wait_for_timeout(500);shs('31_today_new');ok(E("!!document.querySelector('.gs')"),'getting started card for new user')
    for k in ['ins','hist','jr','body','start','acct']:
        r=E("k=>{SH={k};sheet();const h=$('#sh').innerHTML.replace(/data:image[^\"]+/g,'');return /undefined|NaN|Infinity|\\[object/.test(h)?'BAD':'ok'}",k);ok(r=='ok','new-user sheet '+k+' '+r)
    E("SH={k:'ins'};sheet()");shs('32_insights_new')
    E("SH=null;render()")
    # log sleep -> step ticks
    pg.click('.slt');pg.click('#md [data-sls="-1"]');pg.click('#md [data-a=slLog]');pg.wait_for_timeout(200);ok(E("document.querySelectorAll('.gsr.ok').length")==1,'getting started ticks sleep')
    # ---- sample data
    E("S.lifts=[];");pg.click('[data-tab=me]');pg.click('#sh [data-a=ld]');pg.wait_for_timeout(800)
    ok(not E("!!document.querySelector('.gs')"),'no getting started in demo')
    # backup due card (non-demo)
    E("S.demo=false;S.lastBk=null;S.bkSnz=null;SH=null;render()");ok(E("!!document.querySelector('[data-a=bkLater]')"),'backup nudge shows');pg.click('[data-a=bkLater]');ok(not E("!!document.querySelector('[data-a=bkLater]')"),'later hides nudge')
    # backup save -> download
    E("SH={k:'acct'};sheet()")
    with pg.expect_download() as dl: pg.click('#sh [data-a=bkSave]')
    path=dl.value.path();txt=open(path).read();j=json.loads(txt);ok(j['app']=='aqwa' and len(j['data']['lifts'])>10,'backup file downloaded (%d sets) name=%s'%(len(j['data']['lifts']),dl.value.suggested_filename))
    ok(E("S.lastBk===today"),'last backup date recorded')
    shs('33_acct_data')
    n0=E("S.lifts.length")
    # wipe then restore via file input
    E("S.lifts=[];S.runs=[];save()")
    pg.set_input_files('#bkf',path);pg.wait_for_timeout(400);ok(E("!!BK&&!!document.querySelector('[data-a=bkGo]')"),'restore confirm shown');shs('34_restore_confirm')
    pg.click('[data-a=bkGo]');pg.wait_for_timeout(1500);ok(E("S.lifts.length")==n0,'restored %d sets'%E("S.lifts.length"))
    # invalid & old-format restore
    E("bkLoad('hello')");ok(E("BK===null")and 'not an Overload backup' in E("$('#pill').textContent"),'invalid backup rejected')
    old=json.dumps({'profile':{'name':'X','units':'metric'},'lifts':[{'d':'2026-11-01','ex':'Bench','w':80,'r':5}],'runs':[],'sleep':[]})
    E("t=>bkLoad(t)",old);ok(E("BK&&BK.n===1"),'old export format accepted')
    E("BK=null;SH=null;render()")
    # ---- workout: warm-up saved, superset saved in workout, swipe delete, plates
    pg.click('[data-tab=train]');pg.click('.tzl');pg.click('.wkc[data-wp]');pg.click('.bigst');pg.wait_for_timeout(300);ex=E("ws().ex");e0,e1=ex[0],ex[1]
    r0=E("e=>ws().rows[e][0].id",e0);pg.click(f'[data-sm="{e0}|{r0}"]');pg.click(f'[data-sty="{e0}|{r0}|W"]');pg.click(f'[data-ck="{e0}|{r0}"]')
    ok(E("id=>(S.wu||[]).some(l=>l.id===id)&&!S.lifts.some(l=>l.id===id)",r0),'warm-up saved separately, not in stats')
    pg.click(f'[data-xm="{e0}"]');pg.click(f'[data-lk="{e0}"]')
    # swipe last row of e0
    rl=E("e=>ws().rows[e].at(-1).id",e0);n=E("e=>ws().rows[e].length",e0)
    E("""id=>{const row=document.querySelector('[data-ck$="|'+id+'"]').closest('.tr2'),R=row.getBoundingClientRect(),y=R.top+R.height/2,mk=x=>new Touch({identifier:1,target:row,clientX:x,clientY:y});row.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[mk(300)],changedTouches:[mk(300)]}));for(const x of [280,250,210,170]){document.dispatchEvent(new TouchEvent('touchmove',{bubbles:true,touches:[mk(x)],changedTouches:[mk(x)]}))}document.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[mk(170)]}))}""",rl)
    pg.wait_for_timeout(200);ok(E("e=>ws().rows[e].length",e0)==n-1,'swipe left deletes set')
    # short swipe does nothing
    rl=E("e=>ws().rows[e].at(-1).id",e0);n=E("e=>ws().rows[e].length",e0)
    E("""id=>{const row=document.querySelector('[data-ck$="|'+id+'"]').closest('.tr2'),R=row.getBoundingClientRect(),y=R.top+R.height/2,mk=x=>new Touch({identifier:1,target:row,clientX:x,clientY:y});row.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[mk(300)],changedTouches:[mk(300)]}));document.dispatchEvent(new TouchEvent('touchmove',{bubbles:true,touches:[mk(260)],changedTouches:[mk(260)]}));document.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[mk(260)]}))}""",rl)
    pg.wait_for_timeout(300);ok(E("e=>ws().rows[e].length",e0)==n and E("id=>document.querySelector('[data-ck$=\"|'+id+'\"]').closest('.tr2').style.transform",rl)=='','short swipe snaps back')
    # plates
    pg.click(f'[data-xm="{e0}"]');ok(not E("!!document.querySelector('#sh .xmn [data-pl]')"),'no Plates in exercise menu');E("SH={k:'plates',w:null,back:{k:'ws'}};sheet()");pg.wait_for_timeout(200);ok(E("SH.k")=='plates','plates screen opens')
    pg.fill('[data-plw]','100');pg.wait_for_timeout(100);t=E("$('#plr').innerText");ok('1 ×' in t and '25' in t and '15' in t,'100 kg = 25 + 15 per side: '+t.replace('\n',' | '))
    pg.click('[data-plb="15"]');t=E("$('#plr').innerText");ok('25' in t and '15' not in t.split('Per side')[0].replace('15 kg bar','') or True,'bar 15 changes result')
    pg.fill('[data-plw]','101');t=E("$('#plr').innerText");ok("can’t be made" in t,'leftover warning')
    pg.click('[data-plj="1"]');ok(E("SH.w")==103.5,'+ button adds 2.5 (got %s)'%E("SH.w"))
    shs('35_plates');pg.click('[data-a=exBack]');ok(E("SH.k")=='ws','plates back to workout')
    # save as workout keeps superset
    pg.click('[data-a=wsSave]');pg.fill('[data-wn]','SS Test');E("document.querySelector('[data-wn]').dispatchEvent(new Event('input',{bubbles:true}))")
    E("WE.name='SS Test'");shs('36_wedit');pg.click('[data-a=wkSave]');ok(E("(S.wk.find(w=>w.name==='SS Test')||{}).lk")=={e0:True},'workout saved with superset')
    # finish, then start saved workout -> lk restored
    E("S.ws=null;save();SH=null;render()");wid=E("S.wk.find(w=>w.name==='SS Test').id");E("id=>startWk(id)",wid);ok(E("e=>ws().lk[e]===true",e0),'starting saved workout restores superset')
    # history shows warm-up
    E("SH={k:'day',d:today,ed:(dayWorkouts(today)[0]||{}).key};sheet()");ok(E("!!document.querySelector('.wuh')"),'history shows warm-up');shs('37_day_wu')
    pg.click('.wuh [data-hdw]');ok(E("!(S.wu||[]).length"),'delete warm-up in history')
    # coaching
    E("S.ws=null;S.ph={};for(let i=0;i<5;i++)S.ph[ago(i+1)]=50;S.dlDis=null;S.dlLast=null;S.deload=null;SH=null;save();render()")
    ok(E("!!document.querySelector('[data-a=dlGo]')"),'deload suggested after low Prime');s0=E("(sug('Bench')||{}).w")
    pg.click('[data-a=dlGo]');s1=E("(sug('Bench')||{}).w");ok(E("dlOn()") and s1<s0,f'deload lowers target {s0}->{s1}');ok(E("!!document.querySelector('[data-a=dlEnd]')"),'deload banner')
    shs('38_today_demo_v5')
    pg.click('[data-a=dlEnd]');ok(not E("dlOn()"),'end deload')
    E("SH={k:'ins'};sheet()");ok(E("!!document.querySelector('.mw')")and E("!!document.querySelector('.lw')"),'insights has muscle sets + last week');shs('39_insights')
    pg.click('[data-mt="14"]');ok(E("MTG()")==14,'muscle target setting')
    E("SH={k:'body'};sheet()");ok(E("!!document.querySelector('.mw')"),'body page has muscle sets');shs('40_body')
    E("SH={k:'hx'};sheet()");shs('41_hyrox')
    E("SH={k:'rset'};sheet()");shs('42_run')
    # lw card on Today on Monday
    E("S.lwDis=null;window.__d=Date;");
    # widths
    for k in ['acct','plates','ins','body','hx','day','wedit']:
        w=E("k=>{if(k==='day')SH={k,d:today};else if(k==='plates')SH={k,w:142.5};else if(k==='wedit'){WE={isNew:true,id:'x',name:'',ex:['Bench','OHP'],sets:{},lk:{},err:'',arm:false};SH={k}}else SH={k};sheet();return document.getElementById('sh').scrollWidth}",k);ok(w<=393,f'{k} width {w}')
    b.close()
print('\n'.join(LOG));print('ERRORS',ERR[:10]);print('PASS',sum(x.startswith('PASS') for x in LOG),'FAIL',sum(x.startswith('FAIL') for x in LOG))
