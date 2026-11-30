// Only listener-facing source information crosses the public boundary.
const pick=(value,keys)=>Object.fromEntries(keys.filter(k=>value?.[k]!==undefined).map(k=>[k,value[k]]));
const eventKeys=['start','duration','tail_seconds','active_until','name','segment_start','segment_end','technique'];
export function publicScore(score,album={}) {
  return {schema:3,album:score.album||album.id,tracks:(score.tracks||[]).map(t=>({
    ...pick(t,['n','title','duration']),title:album.tracks?.find(x=>x.n===t.n)?.title||t.title,
    events:(t.events||[]).map(e=>pick(e,eventKeys))}))};
}
export function publicProvenance(data,album={}) {
  return {schema:3,album:album.id||data.album,artist:album.artist||data.artist||'CROSS',
    day:album.day||data.day,sources:(data.sources||[]).map(s=>pick(s,['name']))};
}

// Editorial correction; original release audio and replay records stay frozen.
export function editionTitles(album) {
  if(album?.id!=='album-2026-11-29'||String(album.seed)!=='608592145899336853')return album;
  const titles=["hh Fontana 01","Minor Grand Fontana 02","piano Minor Fontana 03","Minor Fontana 04","Piano Snaredrum Fontana 05"];
  return {...album,title:'Minor Piano Fontana',title_revision:4,
    ...(album.tracks?{tracks:album.tracks.map(t=>({...t,title:titles[t.n-1]||t.title}))}:{})};
}
