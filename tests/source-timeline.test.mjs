import test from 'node:test';
import assert from 'node:assert/strict';
import {sourceRows} from '../web/source-timeline.js';
test('overlapping sounds remain current together and gaps begin after the last audible end',()=>{
 const rows=sourceRows({duration:30,events:[{name:'B',technique:'loop',start:5,duration:10,gain:1},{name:'A',technique:'tape',start:0,duration:7,active_until:10,gain:1},{name:'C',technique:'freeze',start:20,duration:10,gain:1}]});
 assert.deepEqual(rows.filter(r=>r.gap).map(r=>[r.start,r.end]),[[15,20]]);
 assert.deepEqual(rows.filter(r=>6>=r.start&&6<r.end).map(r=>r.label),['A · tape','B · loop']);
 assert.deepEqual(rows.filter(r=>16>=r.start&&16<r.end).map(r=>r.label),['between sounds']);
});
test('inaudible events are excluded; a silent track has one honest gap',()=>{
 assert.deepEqual(sourceRows({duration:9,events:[{name:'Muted',technique:'loop',start:2,duration:5,gain:0}]}),[{start:0,end:9,label:'between sounds',gap:true}]);
});
