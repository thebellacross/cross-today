import test from 'node:test';
import assert from 'node:assert/strict';
import {matchesDailyOutput} from '../worker/src/edition-release.js';
import {GitHubBucket} from '../worker/src/storage.js';
import {retryable} from '../worker/src/logic.js';

const job = {id:'album-2026-01-03', number:21, config:{engine_ref:'engine-v26',series:{catalog_prefix:'BC'}}};
test('an edition must match the fixed count and engine saved with its job', () => {
  const engine = 'a'.repeat(64);
  const frozen = {...job, seed:'42', config:{...job.config, generation:{tracks:[5,5]}, engine_sha256:engine}};
  const edition = {id:job.id, seed:'42', assets:{}, engine_hash:engine, tracks:[1,2,3,4,5].map(n => ({n}))};
  assert.ok(matchesDailyOutput(frozen, edition));
  assert.equal(matchesDailyOutput(frozen, {...edition, tracks:edition.tracks.slice(1)}), false);
  assert.equal(matchesDailyOutput(frozen, {...edition, tracks:[...edition.tracks.slice(0,4), {n:4}]}), false);
  assert.equal(matchesDailyOutput(frozen, {...edition, engine_hash:'b'.repeat(64)}), false);
  assert.equal(matchesDailyOutput(frozen, {...edition, seed:'24'}), false);
  assert.equal(matchesDailyOutput(frozen, undefined), false);
  assert.ok(matchesDailyOutput({...frozen, config:{generation:{tracks:[5,13]}}}, {...edition, engine_hash:undefined}));
});
test('legacy retention cannot create or reuse public release destinations', async () => {
  const bucket = new GitHubBucket({env:{GITHUB_REPOSITORY:'test/listen'}},'permanent');
  for (const tag of ['kept-test','catalog-2026']) {
    await assert.rejects(bucket.release({repo:'test/listen',tag,public:true}),/disabled/);
  }
});
test('a consumed render cannot restart, while a completed mix can retry delivery',()=>{
  const failed={status:'failed',attempts:1,render_limit:1};
  assert.equal(retryable(failed,Date.now(),{max_attempts:4}),false);
  assert.equal(retryable({...failed,album:{id:'saved'}},Date.now(),{max_attempts:4}),true);
});
