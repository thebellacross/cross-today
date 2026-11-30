import {editionTitles} from '../../web/public-data.js';

export function titleBase(album,track){
  if(track.naming?.version==='purposeful-numbers-1')return track.naming.base;
  const oldRule=album.title_basis?.version==='source-word-chance-titles-5'
    ||(!album.title_basis&&/^album-2026-11-(?:1[6-9]|2[0-8])$/.test(album.id))
    ||(album.id==='album-2026-11-29'&&String(album.seed)==='608592145899336853');
  const suffix=' '+String(track.n).padStart(2,'0');
  return oldRule&&track.title.endsWith(suffix)?track.title.slice(0,-suffix.length):track.title;
}

// Retired editions retain their manifests, so a name's history survives expiry.
export function titleHistory(jobs,beforeDay='9999-12-31'){
  const counts={},records=[];
  for(const job of [...jobs].sort((a,b)=>a.day.localeCompare(b.day))){
    if(!job.album||job.day>=beforeDay||!['published','retired','ready'].includes(job.status))continue;
    const album=editionTitles(job.album);
    for(const track of [...album.tracks].sort((a,b)=>a.n-b.n)){
      const base=titleBase(album,track),number=(counts[base]||0)+1;counts[base]=number;
      records.push({album:album.id,day:job.day,n:track.n,base,number,original_title:track.title});
    }
  }
  return {counts,records};
}

// Correct only the audited ordinal rule; never strip digits from an arbitrary name.
export function purposefulTitles(album,history={}){
  if(album.title_basis?.version!=='source-word-chance-titles-5'||album.title_revision==='purposeful-numbers-1')throw Error('Unsupported naming revision');
  const bases=album.tracks.map(t=>{
    const suffix=' '+String(t.n).padStart(2,'0');if(!t.title.endsWith(suffix))throw Error('Unexpected generated title');return t.title.slice(0,-suffix.length);
  });
  const totals={...history},seen={...history};for(const base of bases)totals[base]=(totals[base]||0)+1;
  return bases.map(base=>{const number=(seen[base]||0)+1;seen[base]=number;return {title:totals[base]>1?`${base} ${String(number).padStart(2,'0')}`:base,naming:{version:'purposeful-numbers-1',base,number}};});
}
