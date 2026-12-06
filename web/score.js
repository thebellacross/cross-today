import {renderScore} from './score-view.js?v=edition-links-1';
import {editionHash,watchEditionNavigation} from './listening-url.js?v=edition-links-1';
watchEditionNavigation();
const status=document.getElementById('score-status'),retry=document.getElementById('score-retry');
async function load(){
  status.textContent='Loading the published score…';retry.hidden=true;document.getElementById('error').textContent='';
  try{
    const {$,get,loadListeningEdition}=await import('./client.js?score='+Date.now());
    const album=await loadListeningEdition();
    $('music-link').href='./'+editionHash(album);
    document.querySelector('nav .active').href='score.html'+editionHash(album);
    const score=await get(album.score);
    renderScore(document.querySelector('.document-panel'),album,score);
    $('title').textContent=album.catalog+' '+album.title;
    status.textContent=`${score.tracks.length} tracks loaded. Open a track to inspect its events.`;
  }catch(error){status.textContent='Score could not be loaded.';document.getElementById('error').textContent=error.message;retry.hidden=false;}
}
retry.onclick=load;load();
