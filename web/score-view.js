import {publicScore} from './public-data.js';
function element(tag,attributes={},text='') {
  const node=document.createElement(tag);
  for(const [key,value]of Object.entries(attributes))node.setAttribute(key,value);
  node.textContent=text;return node;
}
const time=value=>`${Math.floor((value||0)/60)}:${String(Math.floor((value||0)%60)).padStart(2,'0')}`;
const seconds=value=>Number.isFinite(value)?value.toFixed(2):'?';

export function renderScore(root,album,input) {
  const score=publicScore(input,album);
  if(!score.tracks.length)throw Error('The score contains no tracks.');
  const tracks=root.querySelector('[data-score="tracks"]');
  tracks.replaceChildren();root.querySelector('[data-score="provenance"]').replaceChildren();
  root.querySelector('[data-score="edition"]').textContent=`${album.catalog} · ${album.day}`;
  const dark=root.classList.contains('inline-score');
  for(const track of score.tracks) {
    const details=element('details');
    details.append(element('summary',{},`${track.n}. ${track.title} · ${time(track.duration)}`));
    const motifs=track.arrangement.mode==='motivic';
    const identities=motifs?[...new Set(track.events.map(e=>e.motif_id||e.event_id))]:[];
    const lanes=motifs?identities.length:track.lanes||5;
    const canvas=element('canvas',{class:'score-chart',width:'900',height:String(Math.max(100,lanes*24)),role:'img','aria-label':`Timeline for ${track.title}. ${motifs?'Each row follows the same recurring phrase. ':''}Source names and times follow below.`});
    details.append(canvas);const ctx=canvas.getContext('2d');
    for(const event of [...track.events].sort((a,b)=>a.start-b.start)) {
      const lane=motifs?identities.indexOf(event.motif_id||event.event_id):event.lane||0,y=lane/lanes*(canvas.height-10)+5,height=Math.max(5,(canvas.height-20)/lanes-4);
      let color=album.palette[lane%album.palette.length];
      if(dark&&/^#[\da-f]{6}$/i.test(color)) {
        const channels=color.match(/[\da-f]{2}/gi).map(c=>Math.round(parseInt(c,16)*.7+255*.3));
        color=`rgb(${channels.join(',')})`;
      }
      ctx.fillStyle=color;ctx.globalAlpha=.8;
      ctx.fillRect(event.start/track.duration*900,y,Math.max(2,event.duration/track.duration*900),height);
      if(event.tail_seconds){ctx.globalAlpha=.25;ctx.fillRect((event.start+event.duration)/track.duration*900,y,event.tail_seconds/track.duration*900,height);}
      details.append(element('div',{class:'score-event'},`${time(event.start)}–${time(event.start+event.duration)} · ${event.name} [${seconds(event.segment_start)}–${seconds(event.segment_end)}s] · ${event.technique}${event.role?' · '+event.role:''}`));
    }
    if(motifs)details.append(element('p',{},'Each row follows a recurring theme. Its phrases overlap, move into the background, leave space and return.'));
    for(const section of track.arrangement.sections){
      const name=track.events.find(e=>e.event_id===section.foreground)?.name;
      details.append(element('p',{},`${time(section.start)}–${time(section.end)} · ${(section.purpose||'').replaceAll('-',' ')}${name?' · '+name:''}`));
    }
    const download=element('button',{type:'button'},'Download score');
    download.onclick=()=>{
      const url=URL.createObjectURL(new Blob([JSON.stringify({album:album.id,track},null,2)],{type:'application/json'}));
      element('a',{href:url,download:`${album.id}-track-${track.n}-score.json`}).click();
      setTimeout(()=>URL.revokeObjectURL(url),1000);
    };
    details.append(download);tracks.append(details);
  }
}
