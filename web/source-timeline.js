// One persistent row per source occurrence. Earlier sounds move above the
// listening position; manual scrolling never changes audio playback.
export function sourceRows(track) {
  const sounds=(track.events||[]).filter(e=>(e.gain??1)>=.0158).map(e=>({
    start:e.start,end:e.active_until??e.start+e.duration,label:`${e.name} · ${e.technique}`
  })).filter(e=>e.end>e.start).sort((a,b)=>a.start-b.start);
  const gaps=[];let end=0;
  for(const sound of sounds){
    if(sound.start>end+.05)gaps.push({start:end,end:sound.start,label:'between sounds',gap:true});
    end=Math.max(end,sound.end);
  }
  if(track.duration>end+.05)gaps.push({start:end,end:track.duration,label:'between sounds',gap:true});
  return [...sounds,...gaps].sort((a,b)=>a.start-b.start);
}

export class SourceTimeline {
  constructor(view,reduced){
    this.view=view;this.reduced=reduced;this.track=null;this.anchor=-1;
    this.resize=new ResizeObserver(()=>this.center(false));this.resize.observe(view);
  }
  message(text){
    this.track=null;this.anchor=-1;this.position=null;
    const p=document.createElement('p');p.className='source-message';p.textContent=text;
    this.view.replaceChildren(p);
  }
  center(animate){
    const row=this.nodes?.[this.anchor];if(!row)return;
    this.view.scrollTo({top:row.offsetTop-(this.view.clientHeight-row.offsetHeight)/2,
      behavior:animate&&!this.reduced.matches?'smooth':'auto'});
  }
  update(track,position){
    if(!track)return;
    if(this.track!==track){
      this.track=track;this.anchor=-1;this.position=null;this.rows=sourceRows(track);
      const list=document.createElement('ul');list.setAttribute('aria-label','Sound source timeline');
      this.nodes=this.rows.map(row=>{const li=document.createElement('li');li.textContent=row.label;list.append(li);return li;});
      this.view.replaceChildren(list);
    }
    let anchor=-1;
    this.rows.forEach((row,i)=>{
      const current=position>=row.start&&position<row.end,node=this.nodes[i];
      node.classList.toggle('current',current);node.classList.toggle('past',position>=row.end);
      if(current){node.setAttribute('aria-current','true');if(anchor<0||row.start>this.rows[anchor].start)anchor=i;}
      else node.removeAttribute('aria-current');
    });
    if(anchor!==this.anchor){
      this.anchor=anchor;
      this.center(this.position!==null&&position>=this.position&&position-this.position<2);
    }
    this.position=position;
  }
}
