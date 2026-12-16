'use strict';
// FERNANDITO: standalone educational math modules, no policy feedback.
const {rank,deck}=require('./dolly-v04.cjs');
const names=['high_card','pair','two_pair','three_kind','straight','flush','full_house','four_kind','straight_flush'];
const valid=new Set(deck());
function classifyStreet(cards,board){
 if(!Array.isArray(cards)||cards.length!==2||!Array.isArray(board)||![3,4].includes(board.length))throw new RangeError('invalid street');
 const all=[...cards,...board];
 if(new Set(all).size!==all.length||all.some(c=>!valid.has(c)))throw new RangeError('invalid cards');
 const r=rank(all);
 return Object.freeze({street:board.length===3?'flop':'turn',category:names[r[0]],rank:r});
}
function exposure(initial,committed,available){
 if(![initial,committed,available].every(Number.isSafeInteger)||initial<=0||committed<0||available<0||initial-committed!==available)throw new RangeError('invalid accounting');
 return Object.freeze({initial,committed,available,lossUpperBoundBeforeNewContribution:committed,totalLossUpperBound:initial,exposureFraction:committed/initial});
}
// An accounting quote is not a recommendation or prediction of winnings.
function costBreakdown(initial,committed,available,additional){
 const before=exposure(initial,committed,available);
 if(!Number.isSafeInteger(additional)||additional<0||additional>available)throw new RangeError('invalid hypothetical contribution');
 const after=exposure(initial,committed+additional,available-additional);
 return Object.freeze({additional,before,after});
}
module.exports={classifyStreet,exposure,costBreakdown};
