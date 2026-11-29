// Listener data is an allowlist. Full replay plans and preference decisions
// belong to authenticated storage, not to the score shown on the public site.
const pick=(value,keys)=>Object.fromEntries(keys.filter(k=>value?.[k]!==undefined).map(k=>[k,value[k]]));
const eventKeys=['event_id','section_id','start','duration','tail_seconds','active_until','lane','role','action','relation_to','name','segment_start','segment_end','technique','gain','motif_id','operations'];
export function publicScore(score,album={}) {
  return {schema:2,album:score.album||album.id,tracks:(score.tracks||[]).map(t=>{
    const arrangement=t.arrangement||t.plan?.development||{};
    return {...pick(t,['n','title','duration','form','process','lanes']),
      title:album.tracks?.find(x=>x.n===t.n)?.title||t.title,
      events:(t.events||[]).map(e=>pick(e,eventKeys)),
      arrangement:{...pick(arrangement,['mode','arc']),sections:(t.arrangement?.sections||t.plan?.sections||t.sections||[]).map(s=>pick(s,['section_id','start','end','purpose','foreground']))}};
  })};
}
export function publicProvenance(data,album={}) {
  return {schema:2,album:album.id||data.album,artist:album.artist||data.artist||'CROSS',
    day:album.day||data.day,seed:album.seed||data.seed,
    sources:(data.sources||[]).map(s=>pick(s,['name','seconds','channels','sample_rate'])),
    description:'CROSS composes with recordings selected from the artist’s own sound collection. Chance helps shape their timing, layers and transformations.'};
}

// Editorial correction; original release audio and replay records stay frozen.
export function editionTitles(album) {
  if(album?.id!=='album-2026-11-29'||String(album.seed)!=='608592145899336853')return album;
  const titles=["hh Fontana 01","Minor Grand Fontana 02","piano Minor Fontana 03","Minor Fontana 04","Piano Snaredrum Fontana 05"];
  return {...album,title:'Minor Piano Fontana',title_revision:4,
    ...(album.tracks?{tracks:album.tracks.map(t=>({...t,title:titles[t.n-1]||t.title}))}:{})};
}
