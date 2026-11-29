// The fragment identifies the edition. Track selection has its own explicit
// parameter in shared links; old unpadded fragments still open the right track.
export function editionHash(album){
  const digits=String(album.catalog||'').match(/\d+$/)?.[0];
  if(digits)return '#'+digits.padStart(3,'0');
  return Number.isSafeInteger(album.number)&&album.number>=0?'#'+String(album.number).padStart(3,'0'):'';
}

export function initialTrack(href,album){
  const url=new URL(href),legacy=/^#[1-9]\d?$/.test(url.hash)?url.hash.slice(1):null;
  const value=url.searchParams.has('track')?url.searchParams.get('track'):legacy;
  const number=/^[1-9]\d*$/.test(value||'')?Number(value):0;
  return number>=1&&number<=album.tracks.length?number-1:0;
}

export function listeningURL(href,album,index,{share=false,local=false}={}){
  const url=new URL(href);url.hash=editionHash(album);
  if(share&&!local)url.searchParams.set('album',album.id);
  if(share||url.searchParams.has('track'))url.searchParams.set('track',String(index+1));
  return url;
}
