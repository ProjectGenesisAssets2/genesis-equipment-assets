'use strict';
// Fictional practice character. Presentation only: no strategy, no decision inputs.
const assert=require('node:assert/strict');
const {rank,riverEquity}=require('./dolly-v04.cjs');
const {classifyStreet,exposure,costBreakdown}=require('./modular-m02-m03-m05-m06.cjs');
const lines=Object.freeze({
 win:Object.freeze(['Buena mano. Seguimos.','Esta vez las cartas acompañaron.','Una mano más; todavía queda partida.']),
 loss:Object.freeze(['Bien jugado. A seguir.','No todas salen como uno espera.','La próxima empieza de cero.']),
 tie:Object.freeze(['Nos toca compartir el pozo.','Un empate también cuenta.','Tablas. Seguimos.']),
 fold:Object.freeze(['Mano cerrada. Seguimos.','Una mano menos, muchas por delante.','A preparar la próxima.'])
});
function practiceReaction(event,variant=0){
 if(!Object.hasOwn(lines,event)||!Number.isSafeInteger(variant)||variant<0)throw new RangeError('invalid reaction');
 return Object.freeze({speaker:'Dolly',disclosure:'IA de práctica',message:lines[event][variant%lines[event].length]});
}
function verify(){
 for(const event of Object.keys(lines)){
  const messages=new Set();
  for(let i=0;i<3;i++){
   const r=practiceReaction(event,i);
   assert.equal(r.disclosure,'IA de práctica'); messages.add(r.message);
   assert.deepEqual(r,practiceReaction(event,i+3));
  }
  assert.equal(messages.size,3);
 }
 assert.throws(()=>practiceReaction('raise'),RangeError);
 assert.throws(()=>practiceReaction('win',-1),RangeError);
 console.log('M10',JSON.stringify({events:4,reactions:12,identity_disclosed:true,source_fidelity_verified:false,policy_changed:false}));
 // End-to-end educational display fixtures: all modules are read-only.
 const scenarios=[
  {cards:['As','Ks'],board:['Qs','Js','Ts','2d','3c'],cats:['straight_flush','straight_flush'],counts:[990,0,0],event:'win'},
  {cards:['2h','3d'],board:['As','Ks','Qs','Js','Ts'],cats:['high_card','high_card'],counts:[0,990,0],event:'tie'},
  {cards:['2s','2d'],board:['Kh','Kd','Kc','Ks','3h'],cats:['full_house','four_kind'],counts:[0,10,980],event:'loss'}
 ];
 for(const q of scenarios){
  assert.equal(classifyStreet(q.cards,q.board.slice(0,3)).category,q.cats[0]);
  assert.equal(classifyStreet(q.cards,q.board.slice(0,4)).category,q.cats[1]);
  const r=riverEquity({cards:q.cards,board:q.board,opponents:1});
  assert.deepEqual([r.win,r.tie,r.loss],q.counts);
  assert.equal(r.total,990);
  const before=exposure(10000,1000,9000);
  const after=costBreakdown(10000,1000,9000,500);
  assert.deepEqual(after.before,before);
  assert.equal(after.after.committed,1500);
  assert.equal(after.after.available,8500);
  assert.equal(practiceReaction(q.event).disclosure,'IA de práctica');
 }
 console.log('M11',JSON.stringify({integrated_display_fixtures:scenarios.length,river_enumerations:scenarios.length*990,policy_changed:false,training_performed:false,scope:'integrated educational math and character presentation; not competitive improvement'}));
}
module.exports={practiceReaction};
if(require.main===module)verify();
