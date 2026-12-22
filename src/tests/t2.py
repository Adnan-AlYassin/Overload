from chrome import CHROME, ARGS
import json,sys,time
from playwright.sync_api import sync_playwright
ERR=[];LOG=[]
def ok(c,m):
    LOG.append(('PASS ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=ARGS)
    ctx=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=False)
    FC="".join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(http://localhost:8765/_fonts/{n})}}" for f,w,n in [('Big Shoulders Display',700,'big-shoulders-display-latin-700-normal.woff2'),('Big Shoulders Display',800,'big-shoulders-display-latin-800-normal.woff2'),('DM Sans',400,'dm-sans-latin-400-normal.woff2'),('DM Sans',500,'dm-sans-latin-500-normal.woff2'),('DM Sans',700,'dm-sans-latin-700-normal.woff2')])
    ctx.route('**/*',lambda r:r.fulfill(body=FC,content_type='text/css') if 'fonts.googleapis' in r.request.url else (r.abort() if 'localhost' not in r.request.url else r.continue_()))
    pg=ctx.new_page()
    pg.on('pageerror',lambda e:ERR.append('PAGEERR '+str(e)))
    pg.on('console',lambda m:ERR.append('CONSOLE '+m.text) if m.type=='error' and 'ERR_FAILED' not in m.text and 'Failed to load resource' not in m.text else None)
    U='http://localhost:8765/'
    pg.goto(U);pg.wait_for_timeout(500)
    st={'in':True,'profile':{'name':'Adnan','units':'metric','goals':['strength','hyrox'],'days':4,'need':8},'lifts':[],'runs':[],'sleep':[],'ex':{'Squat':['Quads','Glutes','Core'],'Bench':['Chest','Triceps','Shoulders'],'Deadlift':['Back','Hamstrings','Glutes'],'OHP':['Shoulders','Triceps'],'Row':['Back','Biceps']}}
    pg.evaluate("s=>{localStorage.setItem('pr1',JSON.stringify(s))}",st);pg.reload();pg.wait_for_timeout(700)
    E=lambda js,*a:pg.evaluate(js,*a)
    sh=lambda n,full=False:pg.screenshot(path='shots/'+n+'.png',full_page=full)
    def shs(n):  # screenshot the sheet content fully
        E("document.getElementById('sh').scrollTop=0");h=E("document.getElementById('sh').scrollHeight")
        pg.set_viewport_size({'width':393,'height':min(max(h,852),6000)});pg.wait_for_timeout(250);sh(n);pg.set_viewport_size({'width':393,'height':852})
    sh('01_today_empty',True)
    # smoke every sheet empty
    KS=['start','ws','pick','wks','hist','jr','ins','body','acct','rset','hx','legal']
    for k in KS+['day','exd','swap','sum']:
        r=E("k=>{try{if(k==='day')SH={k,d:today};else if(k==='exd')SH={k,ex:'Bench'};else if(k==='swap'){addEx('Bench');SH={k,ex:'Bench'}}else SH={k};sheet();const h=$('#sh').innerHTML;return /undefined|NaN|\\[object/.test(h.replace(/data:image[^\"]+/g,''))?'BAD':'ok'}catch(e){return 'ERR '+e.message}}",k)
        ok(r=='ok','empty sheet '+k+': '+r)
    E("S.ws=null;SH=null;render()")
    # load sample data via account
    pg.click('[data-tab=me]');pg.click('#sh [data-a=ld]');pg.wait_for_timeout(1200);sh('02_today_demo',True)
    for k in KS+['day','exd']:
        r=E("k=>{try{if(k==='day')SH={k,d:ago(1)};else if(k==='exd')SH={k,ex:'Bench'};else SH={k};sheet();const h=$('#sh').innerHTML;return /undefined|NaN|\\[object/.test(h.replace(/data:image[^\"]+/g,''))?'BAD':'ok'}catch(e){return 'ERR '+e.message}}",k)
        ok(r=='ok','demo sheet '+k+': '+r)
    E("SH=null;render()")
    # START -> recommended workout
    pg.click('[data-tab=train]');pg.wait_for_timeout(300);sh('03_start')
    pg.click('.tzl');pg.click('.wkc[data-wp]');pg.click('.bigst');pg.wait_for_timeout(400)
    ex=E("ws().ex");ok(len(ex)>0,'workout started '+str(ex))
    shs('04_ws_start')
    e0,e1_=ex[0],ex[1]
    ids=E("e=>ws().rows[e].map(r=>r.id)",e0)
    # row1 type weight + reps then blur
    pg.fill(f'input[data-id="{ids[0]}"][data-k="w"]','60');pg.fill(f'input[data-id="{ids[0]}"][data-k="r"]','8');pg.click('h1, .wbar',force=True) if False else E("document.activeElement.blur()")
    pg.wait_for_timeout(300)
    r=E("e=>ws().rows[e][0]",e0);ok(r['ok']==1 and r['w']==60 and r['r']==8,'set1 logged by typing '+json.dumps(r))
    ok(E("!!document.getElementById('rbt')"),'rest timer started after set')
    # row2 reps only
    pg.fill(f'input[data-id="{ids[1]}"][data-k="r"]','7');E("document.activeElement.blur()");pg.wait_for_timeout(300)
    r=E("e=>ws().rows[e][1]",e0);wv=pg.input_value(f'input[data-id="{ids[1]}"][data-k="w"]')
    ok(r['ok']==1 and r['w'] is not None and r['r']==7 and wv!='','reps-only filled weight '+json.dumps(r)+' field='+wv)
    # row3 tap number
    pg.click(f'[data-ck="{e0}|{ids[2]}"]');pg.wait_for_timeout(200)
    r=E("e=>ws().rows[e][2]",e0);ok(r['ok']==1 and r['pf']==1,'tap number logs ghost '+json.dumps(r))
    # drop set
    pg.click(f'[data-ds="{e0}"]');pg.wait_for_timeout(200)
    r=E("e=>ws().rows[e].at(-1)",e0);ok(r['t']=='D' and r['gw'] is not None,'drop set row '+json.dumps(r))
    prev=E("e=>{const rr=ws().rows[e];return rr[rr.length-2].w}",e0)
    ok(abs(r['gw']-round(prev*.8/2.5)*2.5)<0.01,f'drop ghost 80% of {prev} -> {r["gw"]}')
    # rest picker
    E("REST=null;sheet()")
    pg.click('[data-a=rpick]');pg.wait_for_timeout(200);sh('05_rest_picker')
    pg.click('[data-rq="120"]');pg.wait_for_timeout(300)
    t=pg.text_content('#rbt');ok(t in('2:00','1:59'),'picker 2:00 -> '+t)
    pg.click('[data-ra="15"]');pg.wait_for_timeout(300);t=pg.text_content('#rbt');ok(t in('2:15','2:14','2:13'),'+15 -> '+t)
    pg.click('[data-ra="-15"]');pg.wait_for_timeout(300);t=pg.text_content('#rbt');ok(t in('2:00','1:59','1:58'),'-15 -> '+t)
    sh('06_rest_running')
    pg.click('[data-a=rskip]');pg.wait_for_timeout(300);ok(E("!document.getElementById('rbt')&&!!document.querySelector('[data-a=qrest]')"),'skip returns to idle')
    pg.click('[data-a=rpick]');pg.fill('#rqc','0:05');pg.click('[data-a=rqgo]');pg.wait_for_timeout(300);ok(pg.text_content('#rbt') in ('0:05','0:04'),'custom 0:05')
    pg.wait_for_timeout(5600);ok(E("!document.getElementById('rbt')"),'countdown ended, bar back to idle');ok(E("!$('#pill').hidden && $('#pill').textContent.includes('Rest over')"),'rest over toast')
    pg.click('[data-a=qrest]');pg.wait_for_timeout(300);ok(pg.text_content('#rbt') in ('1:30','1:29'),'quick rest 1:30')
    pg.click('[data-a=rskip]')
    pg.click(f'[data-sm="{e0}|{ids[0]}"]');pg.click(f'[data-sty="{e0}|{ids[0]}|W"]');ok(E("e=>ws().rows[e][0].t",e0)=='' ,'cannot change type of a done set')
    k3=E("e=>ws().rows[e].at(-1).id",e0);pg.click(f'[data-sm="{e0}|{k3}"]');pg.click(f'[data-sty="{e0}|{k3}|F"]');ok(E("e=>ws().rows[e].at(-1).t",e0)=='F','set type menu sets Failure')
    pg.click(f'[data-xm="{e0}"]');ok(E("!!document.querySelector('.xmn')"),'exercise menu opens');pg.wait_for_timeout(400);pg.mouse.click(190,90);pg.wait_for_timeout(500);ok(not E("!!document.querySelector('.xmn')"),'tap outside closes the menu')
    # superset link e0 -> e1, then log set in e0 -> no rest
    pg.click(f'[data-xm="{e0}"]');pg.click(f'[data-lk="{e0}"]');pg.wait_for_timeout(200);ok(E("e=>ws().lk[e]",e0)==True,'superset linked')
    pg.click(f'[data-as="{e0}"]');rid=E("e=>ws().rows[e].at(-1).id",e0)
    pg.click(f'[data-ck="{e0}|{rid}"]');pg.wait_for_timeout(200);ok(E("!document.getElementById('rbt')"),'no rest after first exercise of superset')
    id1=E("e=>ws().rows[e][0].id",e1_);pg.click(f'[data-ck="{e1_}|{id1}"]');pg.wait_for_timeout(200);ok(E("!!document.getElementById('rbt')"),'rest after last exercise of superset')
    shs('07_ws_superset')
    pg.click('[data-a=rskip]')
    # swap third exercise (no sets) or e1 with sets
    e2=ex[2] if len(ex)>2 else None
    if e2:
        pg.click(f'[data-xm="{e2}"]');pg.click(f'[data-sw="{e2}"]');pg.wait_for_timeout(200);shs('08_swap')
        first=E("document.querySelector('[data-swp]').dataset.swp");pg.click('[data-swp]');pg.wait_for_timeout(200)
        nex=E("ws().ex");ok(first in nex and e2 not in nex,f'swap {e2} -> {first}: {nex}')
    pg.click(f'[data-xm="{e1_}"]');pg.click(f'[data-sw="{e1_}"]');pg.fill('[data-swq]','curl');pg.wait_for_timeout(200);ok(E("[...document.querySelectorAll('[data-swp]')].every(b=>/curl/i.test(b.textContent))"),'swap search filters')
    pg.click('[data-swp]');nex=E("ws().ex");ok(e1_ in nex and len(nex)==len(ex)+0+ (1),'swap with done sets keeps old + adds new '+str(nex))
    # PR: big set
    rr=E("e=>ws().rows[e].find(r=>!r.ok).id",e0) if E("e=>ws().rows[e].some(r=>!r.ok)",e0) else None
    pg.click(f'[data-as="{e0}"]');rid=E("e=>ws().rows[e].at(-1).id",e0)
    pg.fill(f'input[data-id="{rid}"][data-k="w"]','200');pg.fill(f'input[data-id="{rid}"][data-k="r"]','5');E("document.activeElement.blur()");pg.wait_for_timeout(500)
    ok(E("!!document.getElementById('cele')"),'PR celebration shown');sh('09_pr')
    pg.click('#cele [data-a=cx]')
    # finish -> summary
    pg.click('[data-a=fin]');pg.wait_for_timeout(500)
    ok(E("SH&&SH.k==='sum'"),'summary opened');shs('10_summary')
    sm=E("SUM");ok(sm['sets']>=6 and len(sm['prs'])>=1,'summary data sets=%d prs=%d vol=%s'%(sm['sets'],len(sm['prs']),sm['vol']))
    pg.click('[data-a=sShare]');pg.wait_for_timeout(1500);ok(E("!!document.querySelector('#cele img')"),'share card image');
    src=E("document.querySelector('#cele img').src");import base64;open('shots/11_sharecard.png','wb').write(base64.b64decode(src.split(',')[1]))
    pg.click('#cele [data-a=cx]');pg.click('[data-a=sDone]');pg.wait_for_timeout(300);ok(E("SH===null"),'done closes')
    sh('12_today_after',True)
    # history
    pg.click('.nvt[data-a=hist]');pg.wait_for_timeout(200);shs('13_history')
    pg.click(f'.cd[data-hd="{E("today")}"]');pg.wait_for_timeout(200);shs('14_day')
    wk=E("document.querySelector('#sh [data-dmn^=w]').dataset.dmn");pg.click(f'[data-dmn="{wk}"]');pg.click(f'[data-ded="{wk}"]');pg.wait_for_timeout(100)
    lid=E("document.querySelector('[data-hl]').dataset.hl")
    pg.fill(f'[data-hl="{lid}"][data-hk="w"]','65');E("document.activeElement.blur()");pg.wait_for_timeout(100)
    ok(E("id=>S.lifts.find(l=>String(l.id)===id).w",lid)==65,'history edit weight')
    n0=E("S.lifts.filter(l=>l.d===today).length");pg.click(f'[data-hdl="{lid}"]');ok(E("S.lifts.filter(l=>l.d===today).length")==n0-1,'history delete set')
    exn=E("document.querySelector('[data-hadd]').dataset.hadd");pg.click(f'[data-hadd="{exn}"]');ok(E("S.lifts.filter(l=>l.d===today).length")==n0,'history add set')
    ok(not E("!!document.getElementById('hxe')"),'no add-exercise dropdown on day page')
    pg.click(f'#sh [data-xd="{exn}"]');pg.wait_for_timeout(200);shs('15_exdetail');pg.click('[data-a=exBack]');ok(E("SH.k")=='day','exd back to day')
    d1=E("ago(1)");pg.click('#sh [data-a=hist]');pg.click('[data-hm="-1"]');pg.click('[data-hm="1"]');
    # past day with run delete
    rd=E("S.runs.at(-1).d");pg.click(f'[data-hd="{rd}"]') if E("d=>!!document.querySelector('[data-hd=\"'+d+'\"]')",rd) else None
    # insights records
    E("SH=null;render()");pg.click('.nvt[data-a=ins]');pg.wait_for_timeout(200)
    ok(E("document.querySelectorAll('.lr').length")>0,'records card has rows')
    pg.click('.lr');ok(E("SH.k")=='exd','record opens detail');pg.click('[data-a=exBack]');ok(E("SH.k")=='ins','exd back to insights')
    # journal
    def d10(yes):
        for i in range(8):
            t=E("D10.q[D10.i][0]");pg.click('[data-d10a="1"]' if t in yes else '[data-d10a="0"]')
        pg.click('[data-a=d10N]');pg.click('[data-a=d10N]');pg.wait_for_timeout(150)
    E("SH=null;render()");pg.click('[data-a=jr]');d10(('alc','caf'));ok(sorted(E("S.jr[today]"))==['alc','caf'],'Daily 10 answers saved')
    pg.click(f'[data-d10="{E("ago(1)")}"]');d10(());ok(E("Array.isArray(S.jr[ago(1)])&&S.jr[ago(1)].length===0"),'all no = nothing to note')
    shs('16_journal');ok(E("jStreak()")>=2,'streak %s'%E("jStreak()"))
    # account quick rest
    E("SH=null;render()");pg.click('.av');pg.click('[data-rest="120"]');ok(E("QR()")==120,'quick rest setting')
    # imperial summary
    E("S.profile.units='imperial';save();SH=null;render()");pg.click('[data-tab=train]');pg.click('.tzl');pg.click('.wkc[data-wp]');pg.click('.bigst');ee=E("ws().ex[0]");i0=E("e=>ws().rows[e][0].id",ee);pg.click(f'[data-ck="{ee}|{i0}"]');pg.click('[data-a=fin]');pg.wait_for_timeout(300)
    ok('lb' in E("$('#sh').innerText"),'imperial summary shows lb');shs('17_summary_lb')
    E("S.profile.units='metric';save();SUM=null;SH=null;render()")
    # old features still fine
    E("SH={k:'rset'};sheet()");pg.click('[data-a=rSim]');pg.wait_for_timeout(2500);pg.click('[data-a=rFin]');pg.wait_for_timeout(300);ok(E("RUN&&RUN.state")in('done','short'),'sim run finishes: '+str(E("RUN.state")))
    E("RUN=null;SH=null;render()");ok(E("typeof init3d==='undefined'&&typeof THREE==='undefined'"),'3D view removed')
    # empty workout finish
    E("SH=null;render()");pg.click('[data-tab=train]');E('openWs()');pg.click('[data-a=fin]');ok(E("SH===null"),'empty finish just toasts')
    # reload persistence
    pg.reload();pg.wait_for_timeout(600);ok(E("S.jr[today].length")==2,'journal persists after reload')
    # global names vs window
    names=E("Object.getOwnPropertyNames(window)")
    b.close()
import re
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','app_v9.js'),encoding='utf-8').read()
tops=set(re.findall(r'^(?:const|let|function)\s+([A-Za-z_$][\w$]*)',src,re.M))
for m in re.finditer(r'^(?:const|let)\s+(.*?);?$',src,re.M):
    pass
print('\n'.join(LOG));print('ERRORS:',ERR[:20])
print('PASS',sum(l.startswith('PASS') for l in LOG),'FAIL',sum(l.startswith('FAIL') for l in LOG))

