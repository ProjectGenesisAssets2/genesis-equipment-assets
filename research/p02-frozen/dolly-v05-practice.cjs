'use strict';
// Experimental offline university game only. Fictional nonredeemable points.
// V04 is a frozen reference; no production integration or training claim.
const fs=require('node:fs');
const {Game,deck,rank,riverEquity,trainingDecision}=require('./dolly-v04.cjs');
const {classifyStreet,costBreakdown}=require('./modular-m02-m03-m05-m06.cjs');
const {practiceReaction}=require('./modular-m10-m11.cjs');
const SCOPE='offline_fichas_no_canjeables';
const R='23456789TJQKA', valid=new Set(deck());
function preflopClass(cards){
 const [a,b]=cards.slice().sort((x,y)=>R.indexOf(y[0])-R.indexOf(x[0]));
 return a[0]===b[0]?a[0]+b[0]:a[0]+b[0]+(a[1]===b[1]?'s':'o');
}
function practiceView(game,seat){
 if(!(game instanceof Game)||game.players.length!==2)throw Error('Solo laboratorio heads-up local');
 const v=game.view(seat);
 if(!v.legal)throw Error('Sin turno');
 return {...v,committed:game.players[seat].total,scope:SCOPE};
}
function decide(v,rng=Math.random){
 if(v.scope!==SCOPE||v.opponents!==1||!v.legal)throw Error('Solo práctica local heads-up');
 const {legal:l,stack,committed,round,bb,pot}=v;
 const contestable=v.contestablePot??pot;
 if(![stack,committed,round,bb,pot,contestable,l.call,l.min,l.max].every(Number.isSafeInteger)
 ||stack<=0||committed<round||round<0||bb<=0||pot<committed||contestable<0||contestable>pot
 ||l.call<0||l.call>stack||l.max!==round+stack||l.min<0||l.min>l.max
 ||l.check!==(l.call===0))throw Error('Vista contable inválida');
 if(!Array.isArray(v.cards)||v.cards.length!==2||!Array.isArray(v.board)||![0,3,4,5].includes(v.board.length)
 ||new Set([...v.cards,...v.board]).size!==v.cards.length+v.board.length
 ||[...v.cards,...v.board].some(c=>!valid.has(c)))throw Error('Cartas inválidas');
 const street=['preflop',null,null,'flop','turn','river'][v.board.length];
 const classification=street==='preflop'?preflopClass(v.cards):street==='river'?
 'rank_'+rank([...v.cards,...v.board])[0]:classifyStreet(v.cards,v.board).category;
 // Same baseline estimator, not an opponent range or a full EV solver.
 const base=trainingDecision(v,rng);
 const exact=street==='river'?riverEquity(v):null;
 const eq=base.equity, odds=l.call/(contestable+l.call||1);
 const callQuote=costBreakdown(committed+stack,committed,stack,l.call);
 const price=l.call/stack, margin=eq-odds;
 const noFuture=!l.check&&!l.raise&&(v.opponentAllIn||l.call===stack||street==='river');
 // This is a model share conditional on a uniformly unknown opponent,
 // not a prediction of future contributions or a guarantee of profit.
 const callModelValue=eq*(contestable+l.call)-l.call;
 let action=base.action,to=base.to,reason='V04_REFERENCE';
 // Candidate coefficients are predeclared experimental choices, not calibrated.
 const budgetFraction=eq>=.85?.50:eq>=.72?.25:eq>=.60?.12:.06;
 // Budget is cumulative within the hand, not renewed on every action.
 const budget=Math.max(0,Math.floor((committed+stack)*budgetFraction)-committed);
 if(noFuture){
  action=callModelValue>=0?'call':'fold';to=undefined;reason='TERMINAL_UNIFORM_MODEL';
 }else if(exact&&exact.loss===0){
  // No modelled losing showdown is possible; never fold a guaranteed share.
  if(action==='fold'){action=l.check?'check':'call';to=undefined;reason='GUARANTEED_SHARE';}
 }else if(action==='call'&&(price>.25||l.call>budget)&&margin<.12){
  action='fold';to=undefined;reason='EXPOSURE_GUARD';
 }else if(action==='raise'){
  const cap=round+budget;
  if(cap<l.min){
   action=l.check?'check':margin>=.045?'call':'fold';to=undefined;reason='RAISE_EXCEEDS_BUDGET';
   if(action==='call'&&(price>.25||l.call>budget)&&margin<.12){action='fold';reason='EXPOSURE_GUARD';}
  }else if(to>cap){
   to=Math.min(l.max,cap);reason='RAISE_CAPPED';
  }
 }
 const additional=action==='raise'?to-round:action==='call'?l.call:0;
 const quote=costBreakdown(committed+stack,committed,stack,additional);
 const decision={action,...(action==='raise'?{to}:{}),reason,street,classification,
  equity:eq,odds,samples:base.samples,baseline:base.action,baselineTo:base.to??null,
  noFuture,callModelValue,callExposure:callQuote.after.exposureFraction,
  exposureBefore:quote.before.exposureFraction,exposureAfter:quote.after.exposureFraction,
  additional,committed,stack,budget,exact:exact?{win:exact.win,tie:exact.tie,loss:exact.loss,total:exact.total}:null};
 return Object.freeze(decision);
}
// Retrospective uses frozen information at the decision and result separately.
// A lost hand is never automatically an incorrect decision.
function review(d,outcome){
 if(!['win','loss','tie','fold'].includes(outcome))throw Error('Resultado inválido');
 const terminalDisagreement=d.noFuture&&((d.action==='call'&&d.callModelValue<0)||(d.action==='fold'&&d.callModelValue>0));
 return {...d,outcome,terminalDisagreement,changed:d.baseline!==d.action||(d.action==='raise'&&d.baselineTo!==d.to),
  diagnosis:terminalDisagreement?'model_disagreement':d.noFuture?'consistent_with_uniform_model':'indeterminate',
  reaction:practiceReaction(outcome).message};
}
const columns=['schema_version','session','hand','decision','street','classification','baseline','baselineTo','action','to','reason','equity','odds','samples','committed','stack','additional','budget','exposureBefore','exposureAfter','callModelValue','outcome','changed','diagnosis'];
function saveReviews(path,rows){
 const keys=new Set();
 const csv=x=>'"'+String(x??'').replace(/"/g,'""')+'"';
 for(const r of rows){
  const k=JSON.stringify([r.session,r.hand,r.decision]);
  if(!r.session||!Number.isSafeInteger(r.hand)||!Number.isSafeInteger(r.decision)||keys.has(k))throw Error('Registro inválido o duplicado');
  keys.add(k);
 }
 const temp=path+'.tmp';fs.writeFileSync(temp,columns.join(',')+'\n'+rows.map(r=>columns.map(c=>csv(c==='schema_version'?'DOLLY_V05_P02':r[c])).join(',')).join('\n')+'\n');fs.renameSync(temp,path);
}
// Small, reproducible session integration exercise. No money, external play,
// opponent profiling or claims of competitive superiority.
function seeded(seed){let s=seed>>>0;return ()=>{s=(s+0x6D2B79F5)>>>0;let t=s;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296;};}
function startSeeded(g,seed){
 const desc=Object.getOwnPropertyDescriptor(globalThis,'crypto'),rng=seeded(seed);
 Object.defineProperty(globalThis,'crypto',{configurable:true,value:{getRandomValues(a){for(let i=0;i<a.length;i++)a[i]=Math.floor(rng()*4294967296);return a;}}});
 try{g.start();}finally{if(desc)Object.defineProperty(globalThis,'crypto',desc);else delete globalThis.crypto;}
}
function sessionExercise(policy,seat,seed,limit=12){
 const initial=10000,g=new Game(2,initial,50,100),rows=[];
 let peak=initial,drawdown=0,maxHandLoss=0,changed=0,actions=0;
 for(let hand=1;hand<=limit;hand++){
  if(g.players.some(p=>p.stack===0))break;
  const before=g.players[seat].stack;
  startSeeded(g,seed+hand*1009);const rng=seeded(seed+hand*2003);
  let count=0;
  while(!g.done){
   if(++count>100)throw Error('Exceso de acciones');
   const i=g.actor,l=g.legal(i);
   if(i===seat){
    const v=practiceView(g,i),d=policy==='V04'?trainingDecision(v,rng):decide(v,rng);
    if(policy!=='V04'&&(d.action!==d.baseline||(d.action==='raise'&&d.to!==d.baselineTo)))changed++;
    g.act(i,d.action,d.to);actions++;
   }else g.act(i,l.check?'check':'call');
  }
  const after=g.players[seat].stack;
  if(g.players.reduce((sum,p)=>sum+p.stack,0)!==2*initial)throw Error('Fichas no conservadas');
  peak=Math.max(peak,after);drawdown=Math.max(drawdown,peak-after);maxHandLoss=Math.max(maxHandLoss,before-after);
  rows.push({policy,seat,seed,hand,before,after,delta:after-before,peak,drawdown});
 }
 return {policy,seat,seed,hands:rows.length,initial,final:g.players[seat].stack,net:g.players[seat].stack-initial,drawdown,maxHandLoss,changed,actions,rows};
}
function verify(){
 const assert=require('node:assert/strict'),os=require('node:os'),path=require('node:path');
 const v={scope:SCOPE,cards:['2h','3d'],board:['As','Ks','Qs','Js','Ts'],opponents:1,stack:1000,committed:100,round:0,bb:10,pot:300,contestablePot:300,position:0,opponentAllIn:true,legal:{call:100,check:false,raise:false,min:200,max:1000}};
 let d=decide(v,()=>.5);assert.equal(d.action,'call');assert.equal(d.exact.tie,990);assert.equal(d.exposureAfter,200/1100);
 const strong={...v,cards:['As','Kd'],board:['Ah','7c','4s','2d','9h'],opponentAllIn:false,legal:{call:0,check:true,raise:true,min:800,max:1000}};
 d=decide(strong,()=>.1);assert.equal(d.baseline,'raise');assert.equal(d.action,'check');assert.equal(d.reason,'RAISE_EXCEEDS_BUDGET');
 const cumulative={...strong,committed:800,pot:1600,contestablePot:1600,legal:{...strong.legal,min:200}};
 d=decide(cumulative,()=>.1);assert.equal(d.baseline,'raise');assert.equal(d.action,'check');assert.equal(d.reason,'RAISE_EXCEEDS_BUDGET');assert(d.budget<200);
 // Non-public fields are not consumed: identical view and seed => identical decision.
 assert.deepEqual(decide(strong,seeded(42)),decide({...strong,rivalCards:['2s','3s'],futureBoard:['4s']},seeded(42)));
 const weak={...v,cards:['2s','2d'],board:['Kh','Kd','Kc','Ks','3h']};
 d=decide(weak,()=>.5);assert.equal(d.action,'fold');assert.equal(d.exact.loss,980);
 assert.equal(review(d,'loss').diagnosis,'consistent_with_uniform_model');
 assert.throws(()=>decide({...v,committed:undefined}));assert.throws(()=>decide({...v,scope:'other'}));
 const classes=new Set(),cards=deck();for(let i=0;i<52;i++)for(let j=i+1;j<52;j++)classes.add(preflopClass([cards[i],cards[j]]));assert.equal(classes.size,169);
 // Smoke test of real game execution, not a performance benchmark.
 const rows=[];let changed=0,actions=0;
 for(let hand=1;hand<=4;hand++){
  const g=new Game(2,10000,50,100);g.start();let k=0,trace=[];
  while(!g.done){
   assert(++k<100);const seat=g.actor,l=g.legal(seat);
   if(seat===1){const a=decide(practiceView(g,seat));trace.push(a);g.act(seat,a.action,a.to);actions++;}
   else g.act(seat,l.check?'check':'call');
  }
  assert.equal(g.players.reduce((s,p)=>s+p.stack,0),20000);
  const outcome=g.players[1].folded?'fold':g.players[1].stack>10000?'win':g.players[1].stack<10000?'loss':'tie';
  trace.forEach((x,i)=>{const r=review(x,outcome);changed+=Number(r.changed);rows.push({...r,session:'smoke',hand,decision:i+1});});
 }
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'dolly-v05-'));try{
  const csv=path.join(dir,'audit.csv');saveReviews(csv,rows);
  assert.equal(fs.readFileSync(csv,'utf8').trim().split('\n').length,rows.length+1);
  assert.throws(()=>saveReviews(csv,[rows[0],rows[0]]));
  if(process.env.DOLLY_REPORT){fs.mkdirSync(process.env.DOLLY_REPORT,{recursive:true});saveReviews(path.join(process.env.DOLLY_REPORT,'decision_audit.csv'),rows);}
 }finally{fs.rmSync(dir,{recursive:true,force:true});}
 const sessions=[];
 for(const seat of [0,1])for(const policy of ['V04','V05-P02'])sessions.push(sessionExercise(policy,seat,27183));
 const summaries=sessions.map(({rows,...s})=>s);
 for(const s of sessions){assert.equal(s.rows.reduce((sum,r)=>sum+r.delta,0),s.net);assert(s.final>=0);assert(s.drawdown>=0);}
 if(process.env.DOLLY_REPORT){
  const fields=['policy','seat','seed','hand','before','after','delta','peak','drawdown'];
  fs.writeFileSync(path.join(process.env.DOLLY_REPORT,'session_balance.csv'),fields.join(',')+'\n'+sessions.flatMap(s=>s.rows).map(r=>fields.map(f=>r[f]).join(',')).join('\n')+'\n');
 }
 console.log(JSON.stringify({scope:SCOPE,version:'V05-P02',fixtures:5,preflopClasses:classes.size,smokeHands:4,decisionRows:rows.length,changed,actions,sessionExercises:summaries,policyChanged:true,trainingPerformed:false,competitiveImprovementVerified:false}));
}
module.exports={practiceView,decide,review,saveReviews,preflopClass,sessionExercise};
if(require.main===module)verify();
