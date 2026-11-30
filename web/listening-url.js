// The fragment identifies the edition, never a track or a saved play position.
export function editionHash(album){
  const digits=String(album.catalog||'').match(/\d+$/)?.[0];
  if(digits)return '#'+digits.padStart(3,'0');
  return Number.isSafeInteger(album.number)&&album.number>=0?'#'+String(album.number).padStart(3,'0'):'';
}

export function listeningURL(href,album,{share=false,local=false}={}){
  const url=new URL(href);url.hash=editionHash(album);url.searchParams.delete('track');
  if(share&&!local)url.searchParams.set('album',album.id);
  return url;
}
