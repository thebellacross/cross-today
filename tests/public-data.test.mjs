import test from 'node:test';
import assert from 'node:assert/strict';
import {publicScore,publicProvenance,editionTitles} from '../web/public-data.js';
import {grooveColor} from '../web/record.js';
test('public score preserves sources and exact timings but drops private fields at every level',()=>{
 const privateData='SECRET_TEST_ONLY';const report={album:'album-fixture',config:privateData,tracks:[{n:1,title:'Flow',duration:30,model:privateData,selection:privateData,events:[{event_id:'a',name:'field.wav',start:2,duration:8,technique:'loop',segment_start:4,segment_end:6,motif_id:'motif-a',role:'foreground',action:'interweave',gain:.7,operations:['private-operation'],source:privateData,source_hash:privateData,unknown:privateData}],plan:{replay:privateData,locks:privateData,context:privateData,development:{mode:'motivic',arc:'weave-and-reprise',materials:privateData},sections:[{start:0,end:30,purpose:'rejoin',foreground:'a',private:privateData}]}}]};
 const result=publicScore(report);assert(!JSON.stringify(result).includes(privateData));assert.equal(result.tracks[0].events[0].name,'field.wav');assert.equal(result.tracks[0].events[0].segment_start,4);assert.deepEqual(publicScore(result),result);assert.deepEqual(Object.keys(result.tracks[0]).sort(),['duration','events','n','title']);assert.deepEqual(Object.keys(result.tracks[0].events[0]).sort(),['duration','name','segment_end','segment_start','start','technique']);
 const p=publicProvenance({seed:'123',config:privateData,sources:[{name:'field.wav',path:privateData}]});assert(!JSON.stringify(p).includes(privateData));assert.equal(p.sources[0].name,'field.wav');
});
test('the corrected album has its own title and corrections are bound to its original seed',()=>{
 const a={id:'album-2026-11-29',seed:'608592145899336853',title:'old',tracks:[{n:1,title:'old'}]};const r=editionTitles(a);
 assert.equal(r.title,'Minor Piano Fontana');assert.equal(r.tracks[0].title,'hh Fontana 01');assert.notEqual(r.title,r.tracks[0].title);assert.equal(a.title,'old');assert.deepEqual(editionTitles({...a,seed:'different'}),{...a,seed:'different'});
});
test('recordings use discrete warm inks, with the pale ink nearest the centre',()=>{
 const outer=grooveColor(0,5),inner=grooveColor(4,5);assert(inner[1]>outer[1]+120);
 assert.deepEqual(grooveColor(2,5),[255,106,50]);
 for(let i=0;i<5;i++){const [r,g,b]=grooveColor(i,5);assert(r>g&&r>b);}
});
