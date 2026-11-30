import test from 'node:test';
import assert from 'node:assert/strict';
import {purposefulTitles,titleHistory} from '../worker/src/listener-titles.js';
const edition={title_basis:{version:'source-word-chance-titles-5'},tracks:['AirUpThere Juno Loops 01','Minor Fusion 02','Fragment Fusion 03','Fragment Fusion 04','back Fsharp Automaton 05','rim Fusion 06'].map((title,i)=>({n:i+1,title}))};
test('only actual same-name groups get their own sequence',()=>{
 const before=structuredClone(edition);
 assert.deepEqual(purposefulTitles(edition).map(t=>t.title),['AirUpThere Juno Loops','Minor Fusion','Fragment Fusion 01','Fragment Fusion 02','back Fsharp Automaton','rim Fusion']);assert.deepEqual(edition,before);
});
test('correction cannot strip an arbitrary title or rewrite an already corrected edition',()=>{
 assert.throws(()=>purposefulTitles({...edition,title_basis:{version:'unknown'}}));
 assert.throws(()=>purposefulTitles({...edition,title_revision:'purposeful-numbers-1'}));
 assert.throws(()=>purposefulTitles({...edition,tracks:[{n:1,title:'5 AM'}]}));
 assert.deepEqual(purposefulTitles({...edition,tracks:[{n:1,title:'5 AM 01'}]}).map(t=>t.title),['5 AM']);
});


test('same-name numbering continues through retired editions and ignores track order',()=>{
 const jobs=[{day:'2026-11-21',status:'retired',album:{id:'album-2026-11-21',tracks:[{n:2,title:'Fragment Fusion 02'}]}}];
 const h=titleHistory(jobs,'2026-12-01');assert.equal(h.counts['Fragment Fusion'],1);
 const next=purposefulTitles(edition,h.counts);assert.equal(next[2].title,'Fragment Fusion 02');assert.equal(next[3].title,'Fragment Fusion 03');
 assert.equal(titleHistory([...jobs,{day:'2026-12-01',status:'published',album:{...edition,tracks:edition.tracks.map((t,i)=>({...t,...next[i]}))}}]).counts['Fragment Fusion'],3);
});
