(function(root){
'use strict';
const LEVEL='RING_HEAD_TILT', SEAT='MISSING_STONE_SUPPORT';
const levelRule='For a ring, compare the setting plane with the local left and right shoulder / band width reference in the same orthographic views. If the original is visibly level and the candidate head is visibly tilted relative to the band, use issue code RING_HEAD_TILT and status fail. Do not confuse camera angle or whole-object rotation with relative tilt. Preserve intentionally slanted or asymmetric designs. If evidence is insufficient use review, never invent an angle.';
const seatRule='For multi-stone, pave, bead-set, channel or row settings preserve every visible stone position, individual bearing ledges, partitions or shared rails/beads appropriate to the original setting. Do not turn a row of stone seats into a broad empty rectangular through-slot with no bearing or retaining metal. A legitimate gallery or cleaning hole is allowed. If clearly missing bearing/retaining metal use issue code MISSING_STONE_SUPPORT and status fail. If the underlying structure is not visible use review; never assume all holes are defects. Do not add metal across an intended opening.';
function rules(mode,product){return ((product?.type==='ring'||product?.type==='auto'||!product?.type)?levelRule+' ':'')+(mode==='production'?seatRule:'');}
function has(q,code){return (q?.issues||[]).some(x=>new RegExp('\\b'+code+'\\b','i').test(String(x)));}
function guard(q,mode,product){if(!q)return q;const level=(product?.type==='ring'||product?.type==='auto'||!product?.type)&&has(q,LEVEL);const seat=mode==='production'&&has(q,SEAT);return level||seat?{...q,status:'fail'}:q;}
function retryLevel(q,product,attempt){return product?.type==='ring'&&!attempt&&q?.status==='fail'&&has(q,LEVEL);}
const api={rules,guard,has,retryLevel,LEVEL,SEAT};root.CZRingQuality468=api;if(typeof module!=='undefined')module.exports=api;
})(typeof window==='undefined'?globalThis:window);
