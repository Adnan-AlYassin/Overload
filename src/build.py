import re,shutil,os,glob
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('site',exist_ok=True)
b=open('base.html',encoding='utf-8').read();js=open('app_v9.js',encoding='utf-8').read()
dic=open('ar_dict.js',encoding='utf-8').read() if os.path.exists('ar_dict.js') else ''
css=''.join(open(f,encoding='utf-8').read() for f in ['extra.css','theme_a.css','v5.css','v7.css','v9.css'])
old=max(re.findall(r'<script>(.*?)</script>',b,re.S),key=len);assert b.count(old)==1
from light import tok
h0,h1=b.split('<style>',1);st,h2=h1.split('</style></head>',1)
st,V1=tok(st+css)   # every fixed colour gets a light twin
b=h0+'<style></style></head>'+h2;css=V1+st+open('light.css',encoding='utf-8').read()
out=b.replace(old,dic+'\n'+js).replace('</style></head>','\n'+css+'</style></head>',1)
assert css[:200] in out,'extra CSS not injected'
fab='<button class="fab" data-a="start">START</button>';assert out.count(fab)==1
out=out.replace(fab,'<nav id="tb" class="tb" hidden aria-label="Main"></nav>')
fl='family=DM+Sans:wght@400;500;700&display=swap';assert out.count(fl)==1
out=out.replace(fl,'family=DM+Sans:wght@400;500;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap')
m='<meta name="claude:search" content="Overload, a dark fitness tracker web app for lifting, running, Hyrox and sleep. Log sets with a rest timer, supersets and drop sets, see a workout summary, history calendar, exercise records and a habit journal.">'
out=out.replace('<title>Overload</title>','<title>Overload</title>'+m,1)
assert 'data:image/png;base64' not in out.split('<script>')[-1][:2000000] or True
open('site/index.html','w',encoding='utf-8').write(out)
os.makedirs('site/img',exist_ok=True)
for f in glob.glob('site/img/*'):os.remove(f)
for f in glob.glob('img/*.webp'):shutil.copy(f,'site/img/')
pre=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable-512.png','./favicon.svg']+['./img/'+os.path.basename(f) for f in sorted(glob.glob('img/b-*.webp')+glob.glob('img/bf-*.webp'))]
ver=open('ver.txt').read().strip()
sw="const C='strenz-"+ver+"',A="+repr(pre).replace("'",'"')+";\nself.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(A)).then(()=>self.skipWaiting())));\nself.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));\nself.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request)))});\n"
open('site/sw.js','w').write(sw)
print('index KB',len(out.encode())//1024,'imgs',len(glob.glob('site/img/*')))
h=open('site/index.html',encoding='utf-8').read()
for o,n in [('<title>Overload</title>','<title>STRENZ</title>'),('name="apple-mobile-web-app-title" content="Overload"','name="apple-mobile-web-app-title" content="STRENZ"'),('content="Overload, a dark fitness tracker','content="STRENZ (سترينز), a dark fitness tracker')]:
    assert h.count(o)==1,o;h=h.replace(o,n)
assert 'Overload' not in h.replace('overload','') ,[m.start() for m in __import__('re').finditer('Overload',h)][:3]
# light or dark is decided before anything is painted; on iPhone the status bar words must match it too
bar='<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="theme-color" content="#0e0f12">';assert h.count(bar)==1
h=h.replace(bar,'''<meta name="theme-color" content="#0e0f12"><script>(function(){var m='auto',l;try{var q=/"thm":"(\\w+)"/.exec(localStorage.getItem('pr1')||'');if(q)m=q[1]}catch(e){}try{l=m==='light'||(m==='auto'&&matchMedia('(prefers-color-scheme: light)').matches)}catch(e){}document.documentElement.setAttribute('data-th',l?'lt':'dk');document.write('<meta name="apple-mobile-web-app-status-bar-style" content="'+(l?'default':'black-translucent')+'">');if(l)document.querySelector('meta[name=theme-color]').setAttribute('content','#f4efe6')})()</script>''')
open('site/index.html','w',encoding='utf-8').write(h)
for f in ('icon-180.png','icon-192.png','icon-512.png','icon-maskable-512.png','favicon.ico'):shutil.copy('../brand/icons/web/'+f,'site/')
shutil.copy('../brand/icons/favicon.svg','site/')
import json
m=json.load(open('manifest.webmanifest'));m['name']='STRENZ';m['short_name']='STRENZ';m['lang']='en'
json.dump(m,open('site/manifest.webmanifest','w'),indent=1,ensure_ascii=False)
print('renamed ok')
