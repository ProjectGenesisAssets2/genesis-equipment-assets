
/* FERNANDITO — Texas Hold'em, fichas de práctica no canjeables. */
(function(root){'use strict';
const R='23456789TJQKA', S='shdc';
const names=['Carta alta','Pareja','Doble pareja','Trío','Escalera','Color','Full','Póker','Escalera de color'];
function rand(n){if(!Number.isSafeInteger(n)||n<1)throw Error('n');const a=new Uint32Array(1),limit=Math.floor(4294967296/n)*n;do{globalThis.crypto.getRandomValues(a)}while(a[0]>=limit);return a[0]%n}
function deck(){return Array.from(R,r=>Array.from(S,s=>r+s)).flat()}
function shuffle(d){for(let i=d.length-1;i>0;i--){const j=rand(i+1);[d[i],d[j]]=[d[j],d[i]]}return d}
function cmp(a,b){for(let i=0;i<Math.max(a.length,b.length);i++){const v=(a[i]||0)-(b[i]||0);if(v)return Math.sign(v)}return 0}
function five(cs){const rs=cs.map(c=>R.indexOf(c[0])+2).sort((a,b)=>b-a),counts={};rs.forEach(r=>counts[r]=(counts[r]||0)+1);const g=Object.entries(counts).map(([r,c])=>[c,+r]).sort((a,b)=>b[0]-a[0]||b[1]-a[1]);const u=[...new Set(rs)];if(u.includes(14))u.push(1);const straight=u.length>=5&&u[0]-u[4]===4?u[0]:u.includes(14)&&[5,4,3,2].every(x=>u.includes(x))?5:0,flush=cs.every(c=>c[1]===cs[0][1]);if(flush&&straight)return[8,straight];if(g[0][0]===4)return[7,g[0][1],g[1][1]];if(g[0][0]===3&&g[1][0]===2)return[6,g[0][1],g[1][1]];if(flush)return[5,...rs];if(straight)return[4,straight];if(g[0][0]===3)return[3,g[0][1],...g.slice(1).map(x=>x[1])];if(g[0][0]===2&&g[1][0]===2)return[2,g[0][1],g[1][1],g[2][1]];if(g[0][0]===2)return[1,g[0][1],...g.slice(1).map(x=>x[1])];return[0,...rs]}
function rank(cs){if(cs.length<5||cs.length>7||new Set(cs).size!==cs.length||cs.some(c=>typeof c!=='string'||c.length!==2||!R.includes(c[0])||!S.includes(c[1])))throw Error('Cartas inválidas');let best=null;for(let a=0;a<cs.length-4;a++)for(let b=a+1;b<cs.length-3;b++)for(let c=b+1;c<cs.length-2;c++)for(let d=c+1;d<cs.length-1;d++)for(let e=d+1;e<cs.length;e++){const v=five([cs[a],cs[b],cs[c],cs[d],cs[e]]);if(!best||cmp(v,best)>0)best=v}return best}
// All game amounts are integer hundredths of a practice chip.
function amountText(n){return (n/100).toLocaleString('es-AR',{minimumFractionDigits:2,maximumFractionDigits:2})}
function parseAmount(s){const m=String(s).match(/^(\d+)(?:[.,](\d{1,2}))?$/);if(!m)return NaN;const n=Number(m[1])*100+Number((m[2]||'').padEnd(2,'0'));return Number.isSafeInteger(n)?n:NaN}
function split(value,winners,payouts){const share=Math.floor(value/winners.length),rem=value%winners.length;winners.forEach((i,j)=>payouts[i]+=share+(j<rem?1:0))}
function settle(players,board,button){const payouts=players.map(()=>0),pots=[],levels=[...new Set(players.map(p=>p.total).filter(n=>n>0))].sort((a,b)=>a-b);let prev=0;for(const level of levels){const contributors=players.map((p,i)=>p.total>=level?i:-1).filter(i=>i>=0),value=(level-prev)*contributors.length;prev=level;const eligible=contributors.filter(i=>!players[i].folded);if(contributors.length===1){pots.push({value,winners:contributors,refund:true});continue}if(!eligible.length)throw Error('Pozo sin elegibles');const last=pots.at(-1);if(last&&!last.refund&&last.eligible.join(',')===eligible.join(',')){last.value+=value;continue}pots.push({value,eligible,refund:false})}for(const pot of pots){if(!pot.refund){const eligible=pot.eligible;let winners=eligible.slice();if(eligible.length>1){const ranks=eligible.map(i=>rank([...players[i].cards,...board]));let best=ranks[0];ranks.forEach(r=>{if(cmp(r,best)>0)best=r});winners=eligible.filter((_,j)=>cmp(ranks[j],best)===0)}winners.sort((a,b)=>((a-button+players.length-1)%players.length)-((b-button+players.length-1)%players.length));pot.winners=winners}split(pot.value,pot.winners,payouts)}return{payouts,pots}}
function allocate(total,weights){const sum=weights.reduce((a,b)=>a+b,0);if(!total)return weights.map(()=>0);if(!sum)throw Error('Asignación sin base');const out=weights.map(w=>Math.floor(total*w/sum)),rem=total-out.reduce((a,b)=>a+b,0);const order=weights.map((w,i)=>({i,rest:(total*w)%sum})).sort((a,b)=>b.rest-a.rest||a.i-b.i);for(let i=0;i<rem;i++)out[order[i].i]++;return out}
function rakeSettlement(players,result){const eligible=result.pots.filter(p=>!p.refund),gross=eligible.reduce((sum,p)=>sum+p.value,0),rake=Math.floor(gross*5/100),attributed=players.map(()=>0),payouts=players.map(()=>0);const fees=allocate(rake,eligible.map(p=>p.value));let j=0;for(const pot of result.pots){const fee=pot.refund?0:fees[j++];const before=players.map(()=>0),after=players.map(()=>0);split(pot.value,pot.winners,before);split(pot.value-fee,pot.winners,after);pot.winners.forEach(i=>{payouts[i]+=after[i];attributed[i]+=before[i]-after[i]});pot.rake=fee;pot.net=pot.value-fee}return{...result,payouts,rake,attributed}}
function rbRate(hands){return 10+Math.min(15,Math.floor(hands*15/501))}
function rbWeek(ms){const local=new Date(ms-3*3600000);local.setUTCHours(0,0,0,0);local.setUTCDate(local.getUTCDate()-(local.getUTCDay()+6)%7);return local.toISOString().slice(0,10)}
function rbFresh(){return{hands:0,attributed:0,credit100:0,paid:0,lastWeek:null,receipts:[]}}
function rbAccrue(wallet,attributed,won){if(!Number.isSafeInteger(attributed)||attributed<0)throw Error('Rake inválido');if(!won)return wallet;wallet.hands++;wallet.attributed+=attributed;wallet.credit100+=attributed*rbRate(wallet.hands);return wallet}
function rbClaim(wallet,ms){const week=rbWeek(ms);if(wallet.lastWeek!==null&&week<=wallet.lastWeek)throw Error('Ya hubo una liquidación esta semana.');const amount=Math.floor(wallet.credit100/100);if(amount<1)throw Error('No hay una centésima de ficha disponible.');wallet.credit100-=amount*100;wallet.paid+=amount;wallet.lastWeek=week;wallet.receipts.unshift({week,amount});return amount}
class Game{
constructor(count=6,stack=1000000,sb=5000,bb=10000){if(!Number.isInteger(count)||count<2||count>9||!Number.isSafeInteger(stack)||stack<bb||!Number.isInteger(sb)||sb<1||!Number.isInteger(bb)||bb<sb)throw Error('Configuración inválida');this.players=Array.from({length:count},(_,i)=>({name:i?['','IA Dolly (práctica)','Luna','Bruno','Vera','Mateo','Sofia','Leo','Mara'][i]:'Vos',bot:i>0,stack,cards:[],folded:false,out:false,round:0,total:0,actedAt:null,last:''}));this.initial=count*stack;this.sb=sb;this.bb=bb;this.button=-1;this.hand=0;this.done=true;this.board=[];this.log=[];this.actor=-1;this.stage='Listo';this.pots=[];this.payouts=[];this.rakeTotal=0;this.handRake=0;this.heroRake=0;}
next(i,pred){for(let k=1;k<=this.players.length;k++){const j=(i+k+this.players.length)%this.players.length;if(pred(this.players[j],j))return j}return -1}
active(){return this.players.filter(p=>!p.out&&!p.folded)}
pot(){return this.done?0:this.players.reduce((n,p)=>n+p.total,0)}
record(s){this.log.unshift(s);if(this.log.length>100)this.log.pop()}
put(i,n){const p=this.players[i];if(!Number.isSafeInteger(n)||n<0||n>p.stack)throw Error('Apuesta inválida');p.stack-=n;p.round+=n;p.total+=n;return n}
start(){if(!this.done)throw Error('Mano activa');if(this.players.filter(p=>p.stack>0).length<2)throw Error('No quedan suficientes jugadores');this.hand++;this.done=false;this.handRake=0;this.heroRake=0;this.board=[];this.pots=[];this.payouts=[];this.log=[];this.stage='Preflop';this.high=this.bb;this.minRaise=this.bb;this.d=shuffle(deck());for(const p of this.players){Object.assign(p,{cards:[],folded:false,out:p.stack===0,round:0,total:0,actedAt:null,last:''})}const n=this.players.filter(p=>!p.out).length;const previousBig=this.big;if(n===2&&this.hand>1){this.big=this.next(previousBig,p=>!p.out);this.button=this.next(this.big,p=>!p.out);this.small=this.button}else{this.button=this.next(this.button,p=>!p.out);this.small=n===2?this.button:this.next(this.button,p=>!p.out);this.big=this.next(this.small,p=>!p.out);}for(let k=0;k<2;k++){let j=this.button;for(let x=0;x<n;x++){j=this.next(j,p=>!p.out);this.players[j].cards.push(this.d.pop())}}this.put(this.small,Math.min(this.sb,this.players[this.small].stack));this.put(this.big,Math.min(this.bb,this.players[this.big].stack));this.players[this.small].last='SB';this.players[this.big].last='BB';this.record('Mano #'+this.hand+' · Ciegas '+amountText(this.sb)+'/'+amountText(this.bb));this.advance(this.big);return this}
legal(i=this.actor){const p=this.players[i];if(this.done||i!==this.actor||!p||p.out||p.folded||!p.stack)return null;const owe=Math.max(0,this.high-p.round),call=Math.min(owe,p.stack),max=p.round+p.stack,full=this.high+this.minRaise,other=this.players.some((x,j)=>j!==i&&!x.out&&!x.folded&&x.stack>0),reopen=p.actedAt===null||this.high-p.actedAt>=this.minRaise,raise=other&&reopen&&max>this.high;return{owe,call,check:owe===0,raise,min:Math.min(full,max),max,full}}
act(i,action,to){const l=this.legal(i);if(!l)throw Error('No es tu turno');const p=this.players[i];if(action==='fold'){p.folded=true;p.last='Fold';p.actedAt=this.high}else if(action==='check'&&l.check){p.last='Check';p.actedAt=this.high}else if(action==='call'&&l.owe>0){this.put(i,l.call);p.last=p.stack?'Call '+amountText(l.call):'All-in '+amountText(l.call);p.actedAt=this.high}else if(action==='raise'&&l.raise&&Number.isSafeInteger(to)&&to>=l.min&&to<=l.max){const old=this.high;this.put(i,to-p.round);this.high=to;if(to-old>=this.minRaise)this.minRaise=to-old;p.actedAt=to;p.last=p.stack?(old?'Raise ':'Bet ')+amountText(to):'All-in '+amountText(to)}else throw Error('Acción no permitida');this.record(p.name+': '+p.last);this.advance(i);return this}
needs(p){return !p.out&&!p.folded&&p.stack>0&&(p.actedAt===null||p.round<this.high)}
advance(from){const alive=this.active();if(alive.length===1)return this.finish(false);const funded=alive.filter(p=>p.stack>0);if(funded.length<2){if(funded.length===1){const p=funded[0],actual=Math.max(...alive.filter(x=>x!==p).map(x=>x.round));if(p.round<actual){this.high=actual;this.actor=this.players.indexOf(p);return}}while(this.board.length<5)this.reveal();return this.finish(true)}const j=this.next(from,p=>this.needs(p));if(j>=0){this.actor=j;return}if(this.board.length===5)return this.finish(true);this.reveal();this.high=0;this.minRaise=this.bb;for(const p of this.players){p.round=0;p.actedAt=null;if(!p.folded&&!p.out)p.last=''}this.actor=this.next(this.button,p=>!p.folded&&!p.out&&p.stack>0)}
reveal(){this.d.pop();if(!this.board.length){this.board.push(this.d.pop(),this.d.pop(),this.d.pop());this.stage='Flop'}else{this.board.push(this.d.pop());this.stage=this.board.length===4?'Turn':'River'}this.record(this.stage+' · '+this.board.join(' '))}
finish(show){const result=settle(this.players,this.board,this.button);result.rake=0;result.attributed=this.players.map(()=>0);this.lastPot=this.pot();this.handRake=result.rake;this.heroRake=result.attributed[0];this.rakeTotal+=result.rake;this.pots=result.pots;this.payouts=result.payouts;this.players.forEach((p,i)=>{p.stack+=this.payouts[i]});this.done=true;this.show=show;this.actor=-1;this.stage=show?'Showdown':'Mano finalizada';const wins=new Set(this.pots.filter(p=>!p.refund).flatMap(p=>p.winners));this.winners=[...wins];this.record(this.winners.map(i=>this.players[i].name+' gana '+amountText(this.payouts[i])+' puntos'+(show?' · '+names[rank([...this.players[i].cards,...this.board])[0]]:'')).join(' / '));if(this.players.reduce((s,p)=>s+p.stack,0)+this.rakeTotal!==this.initial)throw Error('Conservación de fichas')}
view(i){const p=this.players[i],legal=this.legal(i),opponents=this.active().length-1;const pot=this.pot();let contestablePot=pot;if(this.players.length===2&&legal){const rival=this.players[1-i];contestablePot=pot-Math.max(0,rival.total-(p.total+legal.call));}return{cards:p.cards.slice(),board:this.board.slice(),stack:p.stack,round:p.round,pot,contestablePot,opponents,legal,bb:this.bb,opponentAllIn:this.players.length===2&&this.players[1-i].stack===0,position:(i-this.button+this.players.length)%this.players.length,hand:this.hand}}
}
// Política aislada: únicamente recibe cartas propias, comunitarias y datos públicos.
function botDecision(v,profile=0){const l=v.legal;if(!l)throw Error('Sin turno');const known=new Set([...v.cards,...v.board]),unseen=deck().filter(c=>!known.has(c));let equity=0;const trials=75;for(let t=0;t<trials;t++){const d=shuffle(unseen.slice()),board=v.board.slice();while(board.length<5)board.push(d.pop());const own=rank([...v.cards,...board]);let ties=1,loss=false;for(let k=0;k<v.opponents;k++){const op=rank([d.pop(),d.pop(),...board]),c=cmp(own,op);if(c<0){loss=true;break}if(c===0)ties++}if(!loss)equity+=1/ties}equity/=trials;const odds=l.call/(v.pot+l.call||1),noise=(rand(1001)/1000-.5)*.12,aggression=[.02,.08,-.03,.12,-.06,.04][profile%6],fair=1/(v.opponents+1);const strength=equity+noise+aggression;if(l.raise&&strength>Math.max(fair+.15,odds+.12)&&rand(100)<60){const target=Math.round(v.round+l.call+Math.max(v.bb,v.pot*(.45+rand(35)/100)));return{action:'raise',to:Math.max(l.min,Math.min(l.max,target))}}if(l.check)return{action:'check'};if(strength>=odds+.015||l.call<=v.bb&&strength>fair*.8)return{action:'call'};return{action:'fold'}}
// Enumeración exacta para la revisión didáctica heads-up en river.
function riverEquity(v){
 if(v.opponents!==1||v.board.length!==5) return null;
 const known=new Set([...v.cards,...v.board]);
 if(known.size!==7)throw Error('Cartas inválidas');
 const pool=deck().filter(c=>!known.has(c)), own=rank([...v.cards,...v.board]);
 let win=0,tie=0,loss=0;
 for(let a=0;a<pool.length-1;a++)for(let b=a+1;b<pool.length;b++){
   const c=cmp(own,rank([pool[a],pool[b],...v.board]));
   if(c>0)win++;else if(c===0)tie++;else loss++;
 }
 const total=win+tie+loss;
 return {win,tie,loss,total,equity:(win+tie/2)/total};
}
// Adversario de entrenamiento. Solo la vista pública y las cartas propias.
function trainingDecision(v,rng=Math.random, trials=384){
 const l=v.legal;if(!l)throw Error('Sin turno');
 const known=new Set([...v.cards,...v.board]);const pool=deck().filter(c=>!known.has(c));let eq=0;
 const exact=riverEquity(v);
 const odds=l.call/((v.contestablePot??v.pot)+l.call||1);
 let samples=exact?exact.total:trials;
 if(!exact)for(let t=0;t<samples;t++){
   const d=pool.slice();const take=()=>{const j=Math.floor(rng()*d.length);const c=d[j];d[j]=d[d.length-1];d.pop();return c;};
   const b=v.board.slice();while(b.length<5)b.push(take());const own=rank([...v.cards,...b]);let tie=1,loss=false;
   for(let k=0;k<v.opponents;k++){const other=rank([take(),take(),...b]);const c=cmp(own,other);if(c<0)loss=true;else if(c===0)tie++;}if(!loss)eq+=1/tie;
   // More samples around a decision boundary; no real-deck information.
   if(t+1===trials&&trials===384){const e=eq/trials, thresholds=[odds,odds+.045,odds+.115,Math.max(1/(v.opponents+1)+.16,.58)];if(thresholds.some(x=>Math.abs(e-x)<.065))samples=768;}
 }
 eq=exact?exact.equity:eq/samples;const pre=v.board.length===0;const river=v.board.length===5;const pos=v.position===0;const fair=1/(v.opponents+1);
 const a=R.indexOf(v.cards[0][0]),b=R.indexOf(v.cards[1][0]);const suited=v.cards[0][1]===v.cards[1][1],connected=suited&&Math.abs(a-b)===1;
 const pair=a===b;const price=l.call/Math.max(1,v.stack);const edge=eq-odds;const strong=eq>=Math.max(fair+.16,.58);const premium=pre&&((pair&&a>=9)||(Math.max(a,b)===12&&Math.min(a,b)>=10));
 const value=strong&&(l.check||edge>.14);const speculative=pre&&connected&&price<=.035&&pos&&eq>=fair-.10;
 const raise=(fraction,reason)=>({action:'raise',to:Math.min(l.max,Math.max(l.min,Math.round(v.round+l.call+Math.max(v.bb,pre?2*v.bb:v.pot*fraction)))),equity:eq,odds,reason,samples});
 const move=(action,reason)=>({action,equity:eq,odds,reason,samples});
 if(exact&&exact.tie===exact.total)return move(l.check?'check':'call','Empate garantizado por la mesa; no es necesario arriesgar más');
 if(exact&&exact.loss===0&&!l.check&&!l.raise)return move('call','No existe combinación rival que gane; igualación válida');
 // Heads-up, no further betting: use the contestable pot and expected share.
 if(v.opponents===1&&!l.check&&!l.raise&&(l.call===v.stack||v.opponentAllIn===true||river))return move(eq>=odds?'call':'fold','Comparación directa de equity y coste sin apuestas futuras');
 // No fold-equity claims: these are fixed pedagogical heuristics, not solved strategies.
 if(l.raise&&(premium||value)&&rng()<.78)return raise(river?.65:.55,'Iniciativa con mano fuerte estimada');
 if(l.raise&&l.check&&pos&&!river&&eq>fair-.04&&rng()<.16)return raise(.45,'Iniciativa moderada en posición');
 if(l.check)return move('check','Control del pozo');
 if(edge>=.045+(price>.35?.07:0)||speculative)return move('call',speculative?'Mano conectada, coste bajo':'Equity estimada frente al coste');
 return move('fold','Coste excesivo para la equity estimada');
}
const api={riverEquity,trainingDecision,amountText,parseAmount,Game,rank,five,cmp,settle,botDecision,deck,shuffle,names,rbRate,rbWeek,rbFresh,rbAccrue,rbClaim,rakeSettlement};if(typeof module!=='undefined')module.exports=api;else root.Poker=api;
})(globalThis);

