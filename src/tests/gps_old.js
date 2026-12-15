/* The GPS code before v24, kept only so t16 can report the before/after error. */
window.oldFeed=function(la,lo,acc,ts){const R=RUN;if(!R||R.paused||R.state!=='live'||!(acc<=30))return;
if(R.lastRaw){const dtr=(ts-R.lastRaw.ts)/1000;if(dtr<=0)return;if(!R.skip&&hv(R.lastRaw.la,R.lastRaw.lo,la,lo)/dtr>12&&R.bad<3){R.bad++;return}}
R.bad=0;R.lastRaw={la,lo,ts};
if(!R.kf||R.skip){R.skip=false;R.kf={la,lo,v:acc*acc,ts};R.anchor={la,lo,ts};R.pts.push({la,lo,ts,el:R.el,d:R.dist});return}
const k=R.kf,dt=(ts-k.ts)/1000;k.v+=dt*9;const K=k.v/(k.v+acc*acc);k.la+=K*(la-k.la);k.lo+=K*(lo-k.lo);k.v*=(1-K);k.ts=ts;
const d=hv(R.anchor.la,R.anchor.lo,k.la,k.lo);if(d<Math.max(8,acc))return;if(d/Math.max(1,(ts-R.anchor.ts)/1000)>9)return;
R.dist+=d;R.anchor={la:k.la,lo:k.lo,ts};R.pts.push({la:k.la,lo:k.lo,ts,el:R.el,d:R.dist});
if(R.goal){if(!R.half&&R.dist>=R.goal/2){R.half=1;say('Halfway')}if(!R.fin&&R.dist>=R.goal){R.fin=1;say('Goal reached. Great run.')}}
const km=Math.floor(R.dist/UD());
if(km>R.splits.length){const t=R.el-R.lastKmEl;R.lastKmEl=R.el;R.splits.push(t);say(km+(LB()?(km>1?' miles. ':' mile. '):(km>1?' kilometres. ':' kilometre. '))+'Split '+pf(t)+'. Total '+pf(R.el)+'.');runUi(1);return}
runUi()};
