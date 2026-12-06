import test from 'node:test';
import assert from 'node:assert/strict';
import {prepareEdition, titleEdition} from '../worker/src/edition-release.js';
import {GitHubBucket} from '../worker/src/storage.js';
import {retryable} from '../worker/src/logic.js';

const job = {id:'album-2026-01-03', number:21, config:{engine_ref:'engine-v26',series:{catalog_prefix:'BC'}}};
const coordinator = {env:{GITHUB_REPOSITORY:'test/listen'}};
test('reserve the exact engine tag and draft before audio, then apply the finished title',async t=>{
  const calls=[];
  let tag, draft;
  t.mock.method(GitHubBucket.prototype,'api',async function(path,options={}){
    calls.push([path,options.method||'GET']);
    if(path.endsWith('/commits/engine-v26'))return {sha:'engine-commit'};
    if(path.includes('/git/ref/tags/'))return tag;
    if(path.endsWith('/git/refs'))return tag={object:{type:'commit',sha:options.body.sha}};
    if(path.includes('/releases/tags/'))return null;
    if(path.includes('/releases?'))return draft?[draft]:[];
    if(path.endsWith('/releases'))return draft={...options.body,id:314};
    if(path.endsWith('/releases/314')){if(options.body){assert.equal(options.body.tag_name,job.id);Object.assign(draft,options.body);}return draft;}
    throw Error('Unexpected request');
  });
  assert.equal(await prepareEdition(coordinator,job),314);
  assert.equal(await prepareEdition(coordinator,job),314);
  assert.equal(calls.filter(r=>r[1]==='POST').length,2);
  await titleEdition(coordinator,314,job.id,{catalog:'BC021',title:'Test'});
  assert.equal(draft.name,'BC021 Test');assert.equal(draft.draft,true);
  tag.object.sha='different';await assert.rejects(prepareEdition(coordinator,job),/another commit/);
  assert.equal(calls.filter(r=>r[1]==='POST').length,2);
});
test('a consumed render cannot restart, while a completed mix can retry delivery',()=>{
  const failed={status:'failed',attempts:1,render_limit:1};
  assert.equal(retryable(failed,Date.now(),{max_attempts:4}),false);
  assert.equal(retryable({...failed,album:{id:'saved'}},Date.now(),{max_attempts:4}),true);
});
