import test from 'node:test';
import assert from 'node:assert/strict';
import {editionHash, listeningURL, loadPublicEdition} from '../web/listening-url.js';

const home = 'https://thebellacross.github.io/cross-today/';
const previous = {catalog:'BC020', id:'album-2026-12-06', available:true};
const current = {catalog:'BC021', id:'album-2026-12-07', available:true};
const expired = {catalog:'BC019', id:'album-2026-12-05', available:false};
const paths = new Map([
  ['/public/current',current], ['/public/catalog',[current,previous,expired]],
  ['/public/album/'+previous.id,previous], ['/public/album/'+current.id,current]
]);
async function read(path) {
  assert.ok(paths.has(path), 'Unexpected request '+path);
  return paths.get(path);
}

test('the edition number comes from the catalogue independently of date and track',()=>{
  assert.equal(editionHash(current),'#021');
  assert.equal(editionHash({number:0}),'#000');
  assert.equal(editionHash({catalog:'BC1000'}),'#1000');
});

test('existing date links, numbered permalinks and legacy track fragments resolve correctly',async()=>{
  for (const [suffix,expected] of [
    ['',current], ['#021',current], ['#020',previous], ['#3',current],
    ['?track=6#020',previous], ['?album='+previous.id,previous],
    ['?album='+previous.id+'#2',previous], ['?album='+current.id+'#020',previous]
  ]) {
    let identified;
    const edition = await loadPublicEdition(home+suffix,read,item=>{identified=item;});
    assert.equal(edition,expected,suffix);
    assert.equal(listeningURL(home+suffix,identified).href,home+editionHash(expected));
  }
});

test('the same link still opens its edition after the current edition advances',async()=>{
  const next = {catalog:'BC022',id:'album-2026-12-08',available:true};
  const afterMidnight = async path => {
    if(path==='/public/current') return next;
    if(path==='/public/catalog') return [next,current,previous];
    if(path==='/public/album/'+next.id) return next;
    return read(path);
  };
  assert.equal(await loadPublicEdition(home,afterMidnight),next);
  assert.equal(await loadPublicEdition(home+'#022',afterMidnight),next);
  assert.equal(await loadPublicEdition(home+'#021',afterMidnight),current);
});

test('expired and unknown editions never open a different recording',async()=>{
  for(const suffix of ['#019','#022','?album='+expired.id]) {
    await assert.rejects(loadPublicEdition(home+suffix,read),/unavailable/);
  }
  const race = async path => path.startsWith('/public/album/') ? current : read(path);
  await assert.rejects(loadPublicEdition(home+'#020',race),/unavailable/);
});

test('ordinary links and shares use only the edition hash, embeds retain embed mode',()=>{
  const old = home+'index.html?album='+previous.id+'&track=6&embed=1#2';
  assert.equal(listeningURL(old,previous).href,home+'?embed=1#020');
  assert.equal(listeningURL(old,previous,{share:true}).href,home+'#020');
});
