import test from 'node:test';
import assert from 'node:assert/strict';
import {editionHash,listeningURL} from '../web/listening-url.js';
const album={catalog:'BC014',number:14,id:'album-2026-11-30',tracks:Array(7).fill({})};
const home='https://thebellacross.github.io/cross-today/';
test('edition fragment follows the catalogue across future releases',()=>{
  assert.equal(listeningURL(home,album).href,home+'#014');
  assert.equal(editionHash({...album,catalog:'BC015',number:15}),'#015');
  assert.equal(editionHash({...album,catalog:'BC1000',number:1000}),'#1000');
  assert.equal(editionHash({number:0}),'#000');
});
test('old track selectors are removed so a return visit starts at the beginning',()=>{
  for(const suffix of ['#3','#014','?track=6#015','?track=7#014'])assert.equal(listeningURL(home+suffix,album).href,home+'#014');
});
test('shared and embedded links identify the album without carrying the last track',()=>{
  const shared=listeningURL(home+'?track=6#014',album,{share:true});
  assert.equal(shared.hash,'#014');assert.equal(shared.searchParams.get('album'),album.id);assert.equal(shared.searchParams.has('track'),false);
  shared.searchParams.set('embed','1');const next=listeningURL(shared.href,album);
  assert.equal(next.searchParams.get('embed'),'1');assert.equal(next.searchParams.get('album'),album.id);assert.equal(next.searchParams.has('track'),false);
  assert.equal(listeningURL(home,album,{share:true,local:true}).searchParams.has('album'),false);
});
