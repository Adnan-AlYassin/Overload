from chrome import CHROME, ARGS
from playwright.sync_api import sync_playwright
LOG=[];ERR=[]
def ok(c,m):LOG.append(('PASS ' if c else 'FAIL ')+m)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=ARGS)
    ctx=b.new_context(viewport={'width':393,'height':852})
    ctx.route('**/*',lambda r:r.abort() if 'localhost' not in r.request.url else r.continue_())
    pg=ctx.new_page();pg.on('pageerror',lambda e:ERR.append(str(e)))
    E=lambda js,*a:pg.evaluate(js,*a)
    pg.goto('http://localhost:8765/');E("localStorage.clear()");pg.reload();pg.wait_for_timeout(500)
    ok(E("SH.k")=='welcome' and E("!!document.querySelector('[data-a=goIn]')") and not E("!!document.querySelector('[data-a=goSu]')"),'welcome has Get started, no fake signup')
    pg.click('[data-a=goIn]');pg.click('[data-a=goOb]');pg.click('[data-a=nx]');ok('first name' in E("$('#sh').innerText"),'name required')
    pg.fill('[data-ob=name]','Lina');E("document.querySelector('[data-ob=name]').dispatchEvent(new Event('input',{bubbles:true}))");pg.click('[data-o1="units|imperial"]');pg.click('[data-o1="sex|m"]');pg.click('[data-a=nx]')
    pg.click('[data-a=nx]');ok('at least one goal' in E("$('#sh').innerText"),'goal required')
    pg.click('[data-om="goals|muscle"]');pg.click('[data-a=nx]');pg.click('[data-o1="days|5"]');ok('Your plan' not in E("$('#sh').innerText"),'no plan preview')
    pg.click('[data-o1="lvlLift|New"]');pg.click('[data-a=nx]');pg.click('[data-a=bk]');ok(E("ob.step")==2,'back works');pg.click('[data-a=nx]')
    pg.click('[data-a=sk]');pg.wait_for_timeout(2300)
    ok(E("SH===null&&S.in&&S.profile.name==='Lina'&&S.profile.units==='imperial'"),'profile saved')
    ok(E("S.wk.length")==0,'new user gets no preloaded workouts')
    ok(str(E("S.profile.days"))=='5','days per week saved')
    
    ok(E("S.hxr.length===0&&S.tr.length===0"),'no fake Hyrox data for new user')
    ok(E("!nextW()&&!!document.querySelector('.lft')"),'START LIFT there, no workout yet')
    pg.reload();pg.wait_for_timeout(400);ok(E("S.hxr.length===0&&S.tr.length===0"),'still no fake Hyrox after reload')
    # existing user with old fake data gets cleaned
    E("S.fx1=false;S.hxr=[{id:1,d:ago(21),t:[1,2]},{id:99,d:ago(3),t:[3]}];S.tr=[{id:3,d:ago(9),st:['Run'],min:30},{id:1702000000000,d:ago(1),st:['Run'],min:20}];save()");pg.reload();pg.wait_for_timeout(400)
    ok(E("S.hxr.map(x=>x.id).join()")=='99' and E("S.tr.map(x=>x.id).join()")=='1702000000000','old fake Hyrox entries removed, real ones kept')
    # language switch
    E("SH={k:'acct'};sheet()");pg.click('#sh [data-lang=ar]');pg.wait_for_timeout(200)
    ok(E("document.documentElement.dir")=='rtl' and 'الحساب' in E("$('#sh').innerText"),'switch to Arabic in Me')
    E("SH=null;render()");t=E("document.getElementById('m').innerText");ok('النوم' in t and 'العضلات' in t,'Home in Arabic')
    E("toast('Workout saved')");ok(E("$('#pill').textContent")=='التمرين اتحفظ','toasts translated')
    E("SH={k:'acct'};sheet()");pg.click('#sh [data-lang=en]');pg.wait_for_timeout(200);ok(E("document.documentElement.dir")=='ltr' and 'Account' in E("$('#sh').innerText"),'back to English')
    pg.reload();pg.wait_for_timeout(300);ok(E("S.lang")=='en','language remembered')
    # restore from welcome
    E("S.in=false;save()");pg.reload();pg.wait_for_timeout(300);ok(E("SH.k")=='welcome','logged-out shows welcome');
    E("bkLoad(JSON.stringify(bkData()))");ok(E("!!document.querySelector('[data-a=bkGo]')"),'restore from welcome shows confirm')
    # images load
    E("SH=null;S.in=true;save();render()");pg.wait_for_timeout(800)
    ok(E("[...document.querySelectorAll('.bfig img')].every(i=>i.complete&&i.naturalWidth>0)"),'body images load from files')
    sw=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','site','sw.js')).read();ok('img/b-base.webp' in sw and "overload-v" in sw,'service worker precaches body images')
    b.close()
print('\n'.join(LOG));print('ERRORS',ERR[:5]);print('PASS',sum(x.startswith('PASS') for x in LOG),'FAIL',sum(x.startswith('FAIL') for x in LOG))
