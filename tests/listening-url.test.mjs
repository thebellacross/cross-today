import test from 'node:test';
import assert from 'node:assert/strict';
import {editionHash,initialTrack,listeningURL} from '../web/listening-url.js';

const album={catalog:'BC014',number:14,id:'album-2026-11-30',tracks:Array(7).fill({})};
const home='https://thebellacross.github.io/cross-today/';

test('edition fragment follows the catalogue across tracks and future releases',()=>{
  for(let i=0;i<album.tracks.length;i++)assert.equal(listeningURL(home,album,i).href,home+'#014');
  assert.equal(editionHash({...album,catalog:'BC015',number:15}),'#015');
  assert.equal(editionHash({...album,catalog:'BC1000',number:1000}),'#1000');
  assert.equal(editionHash({number:0}),'#000');
});

test('old track links work, while padded edition numbers never select a track',()=>{
  assert.equal(initialTrack(home+'#3',album),2);
  assert.equal(initialTrack(home+'?album='+album.id+'#3',album),2);
  assert.equal(initialTrack(home+'#014',album),0);
  assert.equal(initialTrack(home+'#003',album),0);
  assert.equal(initialTrack(home+'?track=4#3',album),3);
  for(const suffix of ['#999','#artist','?track=0#014','?track=8#014','?track=2.5#014','?track=x#3'])assert.equal(initialTrack(home+suffix,album),0);
  assert.equal(listeningURL(home+'#3',album,2).href,home+'#014');
});

test('share and embed links retain the edition and selected track after reload',()=>{
  const shared=listeningURL(home+'#014',album,2,{share:true});
  assert.equal(shared.hash,'#014');assert.equal(shared.searchParams.get('album'),album.id);
  assert.equal(shared.searchParams.get('track'),'3');assert.equal(initialTrack(shared.href,album),2);
  shared.searchParams.set('embed','1');
  const next=listeningURL(shared.href,album,3);
  assert.equal(next.hash,'#014');assert.equal(next.searchParams.get('embed'),'1');
  assert.equal(next.searchParams.get('album'),album.id);assert.equal(initialTrack(next.href,album),3);
  assert.equal(listeningURL(home,album,2,{share:true,local:true}).searchParams.has('album'),false);
});
