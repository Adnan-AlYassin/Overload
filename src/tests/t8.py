from chrome import CHROME, ARGS
from playwright.sync_api import sync_playwright
exec(open('t6.py').read().split('LOG=[]')[0])
LOG=[];ERR=[]
def ok(c,m):LOG.append(('PASS ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=ARGS)
    ctx=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2)
    ctx.route('**/*',lambda r:r.fulfill(body=FC,content_type='text/css') if 'fonts.googleapis' in r.request.url else (r.abort() if 'localhost' not in r.request.url else r.continue_()))
    pg=ctx.new_page();pg.on('pageerror',lambda e:ERR.append(str(e)))
    E=lambda js,*a:pg.evaluate(js,*a)
    pg.goto('http://localhost:8765/');E("localStorage.clear()");pg.reload();pg.wait_for_timeout(800)
    bad=lambda t:('hyrox' in t.lower()) or ('هايروكس' in t)
    for lang in ['en','ar']:
        E("l=>{S.lang=l;applyDir();render()}",lang);pg.wait_for_timeout(200)
        ok(not bad(E("document.body.innerText")),lang+' welcome has no Hyrox')
        for k in ['goals','legal']:
            E("k=>{try{ob.k=k}catch(e){};SH={k};sheet()}",k);ok(not bad(E("$('#sh').innerText")),f'{lang} {k} no Hyrox')
    # existing user who had picked hyrox goal + hyrox data
    E("""S.lang='en';S.in=true;S.profile={name:'A',units:'metric',goals:['strength','hyrox'],days:3,need:8};buildPlan(3,'Intermediate');const d=seed();S.lifts=d.lifts;save();SH=null;render()""")
    for lang in ['en','ar']:
        E("l=>{S.lang=l;applyDir();SH=null;render()}",lang);ok(not bad(E("$('#m').innerText")),lang+' Today no Hyrox')
        for k in ['start','hist','acct','ins','body','legal','tLift','tRun']:
            r=E("k=>{SH={k};sheet();return $('#sh').innerText}",k);ok(not bad(r),f'{lang} {k} no Hyrox')
    pg.click('[data-tab=train]') if False else None
    E("S.lang='en';applyDir();SH={k:'start'};sheet()");pg.wait_for_timeout(200);pg.screenshot(path='shots/98_train_nohx.png')
    E("SH=null;render()");pg.screenshot(path='shots/99_today_nohx.png',full_page=True)
    b.close()
print('\n'.join(x for x in LOG if x.startswith('FAIL')));print('ERRORS',ERR[:5]);print('PASS',sum(x.startswith('PASS') for x in LOG),'FAIL',sum(x.startswith('FAIL') for x in LOG))
