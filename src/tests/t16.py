# GPS distance accuracy. Realistic GPS tracks (drifting error of 5-10 m, one reading per second,
# turns, short gaps, a locked phone, standing still) against the known true distance.
# Reports the error before (v23 code, kept in gps_old.js) and after (current code).
import os, sys, json
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome import CHROME, ARGS
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = []
def ok(c, m): LOG.append(('PASS ' if c else 'FAIL ') + m)
SEEDS = 25

SIM = r"""
window.gpsSim=(sc,seed,algo,withSpeed)=>{
let s=seed*7919+13;const rnd=()=>{s=(s*16807)%2147483647;return s/2147483647},gau=()=>Math.sqrt(-2*Math.log(rnd()+1e-12))*Math.cos(2*Math.PI*rnd());
// path as polyline in metres
const P=sc.path,cum=[0];for(let i=1;i<P.length;i++)cum.push(cum[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const L=cum.at(-1);
const at=d=>{d=Math.max(0,Math.min(L,d));let i=1;while(i<cum.length-1&&cum[i]<d)i++;const f=(d-cum[i-1])/((cum[i]-cum[i-1])||1);return[P[i-1][0]+f*(P[i][0]-P[i-1][0]),P[i-1][1]+f*(P[i][1]-P[i-1][1]),Math.atan2(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1])*180/Math.PI]};
const la0=31.2156,lo0=29.9553,k=Math.cos(la0*Math.PI/180),t0=1.7e12;
RUN={kf:null,anchor:null,bad:0,lastRaw:null,pc:0,mode:'free',goal:0,phases:[],rounds:0,pi:-1,sim:false,state:'live',el:0,dist:0,pts:[],splits:[],paused:false,lastT:Date.now(),lastKmEl:0,voice:false,gps:'',id:0,tm:0,skip:false};
const sig=sc.noise,tau=sc.tau||60,a=Math.exp(-1/tau),w=Math.sqrt(1-a*a);let bx=gau()*sig,by=gau()*sig,acc=sc.acc0||7;
const pre=sc.pre||0,post=sc.post||0,v=sc.v,T=pre+Math.ceil(L/v)+post;let d=0;
for(let t=0;t<=T;t++){
 const mv=t>pre&&d<L;if(mv)d=Math.min(L,d+v*(1+0.06*Math.sin(t/9)));
 bx=a*bx+w*sig*gau();by=a*by+w*sig*gau();acc=Math.max(4,Math.min(12,acc+gau()*0.4));const st=sc.settle||0,sa=t<st?45-(45-acc)*t/st:acc,se=t<st?(sa-acc)*0.4:0;
 if(sc.gaps&&sc.gaps.some(g=>t>=g[0]&&t<g[1]))continue;
 const [x,y,h]=at(d),wn=sc.white??0.5,nx=x+bx+gau()*(wn+se),ny=y+by+gau()*(wn+se);
 const spd=withSpeed?(mv?Math.max(0,v+gau()*0.25):Math.abs(gau()*0.1)):null,hd=withSpeed&&mv?h+gau()*5:null;
 RUN.el=t;(algo==='old'?oldFeed:feed)(la0+ny/110540,lo0+nx/(111320*k),Math.round(sa),t0+t*1000,spd,hd)}
let out=RUN.dist;if(algo!=='old'&&RUN.gk&&RUN.gk.segs.length)out=gkFinal(RUN.gk).d;RUN=null;return{d:out,L}};
window.gpsPath={
 straight:(len)=>{const P=[];for(let i=0;i<=50;i++){const x=len*i/50;P.push([x,len*0.03*Math.sin(Math.PI*i/50)])}return P},
 oval:()=>{const st=600,r=(2200-2*st)/(2*Math.PI),P=[];for(let i=0;i<=60;i++)P.push([i/60*st,0]);for(let i=1;i<=60;i++){const t=-Math.PI/2+Math.PI*i/60;P.push([st+r*Math.cos(t),r+r*Math.sin(t)])}for(let i=1;i<=60;i++)P.push([st-i/60*st,2*r]);for(let i=1;i<=60;i++){const t=Math.PI/2+Math.PI*i/60;P.push([r*Math.cos(t),r+r*Math.sin(t)])}return P},
 city:()=>[[0,0],[300,0],[300,250],[550,250],[550,0],[800,0],[800,-200],[400,-200],[400,-100],[0,-100]],
 still:()=>[[0,0],[0.001,0]]};
"""

SC = [
  ('Your case: 500 m, nearly straight', {'p': ('straight', 500), 'v': 3.4, 'noise': 6, 'pre': 2, 'post': 3, 'settle': 10}),
  ('500 m, GPS already settled', {'p': ('straight', 500), 'v': 3.4, 'noise': 6, 'pre': 2, 'post': 3}),
  ('500 m, very smooth GPS (iPhone-like)', {'p': ('straight', 500), 'v': 3.4, 'noise': 1.5, 'white': 0.1, 'pre': 2, 'post': 3}),
  ('2.2 km running track (oval)', {'p': ('oval',), 'v': 3.2, 'noise': 6, 'pre': 6, 'post': 4}),
  ('City loop with 90° turns', {'p': ('city',), 'v': 3.0, 'noise': 6, 'pre': 6, 'post': 4}),
  ('Track with two 8 s gaps', {'p': ('oval',), 'v': 3.2, 'noise': 6, 'pre': 6, 'post': 4, 'gaps': [[200, 208], [450, 458]]}),
  ('1 km straight, phone locked 60 s', {'p': ('straight', 1000), 'v': 3.3, 'noise': 6, 'pre': 6, 'post': 4, 'gaps': [[120, 180]]}),
  ('600 m walk around a block', {'p': ('city',), 'v': 1.4, 'noise': 6, 'pre': 6, 'post': 4, 'cut': 600}),
]

def main():
    rows = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=ARGS); pg = b.new_page()
        pg.goto('http://localhost:8765/'); pg.wait_for_timeout(400)
        pg.add_script_tag(path=os.path.join(HERE, 'gps_old.js')); pg.evaluate(SIM + ';0')
        E = lambda js, *a: pg.evaluate(js, *a)
        for name, sc in SC:
            spec = dict(sc); pa = spec.pop('p')
            path = E(f"gpsPath.{pa[0]}({pa[1] if len(pa) > 1 else ''})")
            if 'cut' in spec:  # first N metres of the path
                cut = spec.pop('cut'); P = [path[0]]; dd = 0
                for q in path[1:]:
                    import math; seg = math.dist(P[-1], q)
                    if dd + seg >= cut: f = (cut - dd) / seg; P.append([P[-1][0] + f * (q[0] - P[-1][0]), P[-1][1] + f * (q[1] - P[-1][1])]); break
                    dd += seg; P.append(q)
                path = P
            spec['path'] = path
            res = {}
            for algo in ('old', 'new'):
                errs = []
                for sd in range(SEEDS):
                    r = E("([s,sd,a,w])=>gpsSim(s,sd,a,w)", [spec, sd + 1, algo, sd % 2 == 0])
                    errs.append((r['d'] - r['L']) / r['L'] * 100)
                res[algo] = (sum(errs) / len(errs), max(errs, key=abs))
            L = E("([s])=>gpsSim(s,1,'new',false).L", [spec])
            rows.append((name, L, res))
        # standing still for 90 s
        still = [E("([s,sd])=>gpsSim(s,sd,'new',sd%2==0).d", [{'path': [[0, 0], [0.001, 0]], 'v': 0.0001, 'noise': 7, 'pre': 90, 'post': 0}, sd]) for sd in range(1, 11)]
        still_old = [E("([s,sd])=>gpsSim(s,sd,'old',false).d", [{'path': [[0, 0], [0.001, 0]], 'v': 0.0001, 'noise': 7, 'pre': 90, 'post': 0}, sd]) for sd in range(1, 11)]
        # full Finish path: saved distance and pace use the corrected distance, to the metre
        E("S.runs=[];SH=null;render()")
        fr = E("""(()=>{const P=gpsPath.straight(500);
          const g=window.gpsSim.toString();window.gpsSim2=eval('('+g.replace("RUN=null;return","return")+')');
          gpsSim2({path:P,v:3.4,noise:7,pre:6,post:4},3,'new',true);RUN.el=150;runFinish();const r=S.runs.at(-1);return [r.km,r.sec,RUN.dist]})()""")
        # locked phone: the clock keeps counting through the gap
        E("SH=null;runStart(false)"); E("RUN.lastT=Date.now()-60000"); pg.wait_for_timeout(1300)
        el = E("RUN.el"); E("clearInterval(RUN.tick);try{navigator.geolocation.clearWatch(RUN.id)}catch(e){};RUN=null;SH=null;render()")
        # 3D view is gone
        gone = E("typeof init3d==='undefined'&&typeof b3dHtml==='undefined'&&typeof THREE==='undefined'&&!document.querySelector('script[src*=three]')")
        b.close()
    print('\nGPS distance error vs the true distance (average over %d runs, worst run in brackets)' % SEEDS)
    print('%-36s %8s   %-20s %-20s' % ('Track', 'True', 'Before (v23)', 'After'))
    for name, L, res in rows:
        o, n = res['old'], res['new']
        print('%-36s %6.0f m   %+5.1f%% (%+5.1f%%)     %+5.1f%% (%+5.1f%%)' % (name, L, o[0], o[1], n[0], n[1]))
    print('%-36s %8s   %5.0f m (max %3.0f m)     %5.0f m (max %3.0f m)' % ('Standing still 90 s', '0 m', sum(still_old) / 10, max(still_old), sum(still) / 10, max(still)))
    print()
    R = dict((n, r) for n, L, r in rows)
    a = R['Your case: 500 m, nearly straight']['new']
    ok(abs(a[0]) <= 1.0, f'500 m straight: average error within 1% ({a[0]:+.2f}%)')
    ok(abs(a[1]) <= 4.5, f'500 m straight: worst single run within 4.5% ({a[1]:+.2f}%)')
    for n in ('500 m, GPS already settled', '500 m, very smooth GPS (iPhone-like)', '2.2 km running track (oval)', 'City loop with 90° turns', 'Track with two 8 s gaps'):
        ok(abs(R[n]['new'][0]) <= 1.5 and abs(R[n]['new'][1]) <= (5 if n.startswith('500') else 4), f'{n}: average within 1.5%, worst single run within {5 if n.startswith("500") else 4}% ({R[n]["new"][0]:+.2f}% / {R[n]["new"][1]:+.2f}%)')
    wk = R['600 m walk around a block']['new']
    ok(abs(wk[0]) <= 1.5 and abs(wk[1]) <= 7, f'600 m walk: average within 1.5%, worst within 7% ({wk[0]:+.2f}% / {wk[1]:+.2f}%)')
    lk = R['1 km straight, phone locked 60 s']['new']
    ok(abs(lk[0]) <= 1.5, f'locked phone on a straight: gap joined, average within 1.5% ({lk[0]:+.2f}%)')
    so = sum(abs(r['old'][0]) for n, L, r in rows); sn = sum(abs(r['new'][0]) for n, L, r in rows)
    ok(sn < so, f'overall average error lower than before ({sn/len(rows):.2f}% vs {so/len(rows):.2f}%)')
    sm = R['500 m, very smooth GPS (iPhone-like)']
    ok(abs(sm['new'][0]) <= 0.5 and sm['old'][0] < -0.8, f'smooth GPS: old reads short ({sm["old"][0]:+.2f}%), new within 0.5% ({sm["new"][0]:+.2f}%)')
    ok(sum(still) < sum(still_old) and max(still) <= max(still_old), f'standing still 90 s adds less than before (avg {sum(still)/10:.0f} m, max {max(still):.0f} m; was {sum(still_old)/10:.0f} m, {max(still_old):.0f} m)')
    ok(abs(fr[0] * 1000 - fr[2]) < 1 and fr[0] != round(fr[0], 1), f'saved distance kept to the metre ({fr[0]} km), not rounded to 0.1 km')
    ok(abs(fr[0] - 0.5) / 0.5 < 0.02, f'Finish saves the smoothed distance ({fr[0]*1000:.0f} m for 500 m)')
    ok(abs(el - 61) < 2.5, f'locked phone: the clock keeps counting through the gap ({el:.1f} s)')
    ok(gone, '3D view code and library removed')

main()
for l in LOG: print(l)
f = sum(1 for l in LOG if l.startswith('FAIL'))
print(f'PASS {len(LOG)-f} FAIL {f}')
sys.exit(1 if f else 0)
