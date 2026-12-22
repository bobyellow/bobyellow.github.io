document.addEventListener('DOMContentLoaded', () => {
  const search=document.querySelector('#publication-search'),theme=document.querySelector('#theme-filter'), count=document.querySelector('#publication-count'),empty=document.querySelector('#empty-results');
  const entries=[...document.querySelectorAll('[data-publication]')];
  function filter(){const terms=(search?.value.toLowerCase().trim()||'').split(/\s+/).filter(Boolean), t=theme?.value||'';let n=0;for(const el of entries){const match=(!t||el.dataset.theme===t)&&terms.every(term=>(el.textContent+' '+(el.dataset.search||'')).toLowerCase().includes(term));el.hidden=!match;if(match)n++;}if(count)count.textContent=n+' of '+entries.length+' publications';if(empty)empty.hidden=n!==0}
  search?.addEventListener('input',filter);theme?.addEventListener('change',filter);
  document.querySelector('#reset-filter')?.addEventListener('click',()=>{search.value='';theme.value='';filter();search.focus()});
  if(search)filter();
  for(const b of document.querySelectorAll('[data-copy]'))b.addEventListener('click',async()=>{const content=document.getElementById(b.dataset.copy)?.textContent;try{await navigator.clipboard.writeText(content);b.textContent='Copied';setTimeout(()=>b.textContent='Copy citation',1800)}catch{const r=document.createRange();r.selectNodeContents(document.getElementById(b.dataset.copy));const sel=window.getSelection();sel.removeAllRanges();sel.addRange(r);b.textContent='Citation selected — use Copy'}});
});

function drawFlowArt(canvas) {
  const ctx=canvas.getContext('2d'); if(!ctx) return;
  const W=780,H=510;canvas.width=W;canvas.height=H;ctx.clearRect(0,0,W,H);
  const rnd=(()=>{let n=7241;return ()=>((n=(n*16807)%2147483647)-1)/2147483646})()
  // Faint graticule and contour-like curves provide a sense of geographic space.
  ctx.lineWidth=0.75;ctx.strokeStyle='rgba(153,193,203,.12)';
  for(let j=0;j<8;j++){let y=44+j*57;ctx.beginPath();ctx.moveTo(20,y);ctx.bezierCurveTo(250,y-29,520,y+25,766,y-13);ctx.stroke()}
  for(let j=0;j<11;j++){let x=35+j*71;ctx.beginPath();ctx.moveTo(x+18,22);ctx.bezierCurveTo(x-20,170,x+32,360,x-8,487);ctx.stroke()}
  // Abstract geographic hubs and peripheral clusters, not observations.
  const hubs=[[102,316],[197,161],[312,370],[420,235],[550,117],[666,334],[713,202],[516,412],[302,90]];
  const nodes=[];
  hubs.forEach(([x,y],i)=>{
    const k=[5,8,6,10,7,9,5,4,4][i];const cluster=[];
    for(let j=0;j<k;j++){const a=rnd()*Math.PI*2,r=10+35*rnd();cluster.push([x+Math.cos(a)*r,y+Math.sin(a)*r]);}
    nodes.push(cluster)
  });
  const pairs=[[0,3,9],[0,2,6],[0,4,4],[1,3,12],[1,4,10],[1,5,7],[2,3,8],[2,7,7],[2,6,5],[3,4,13],[3,5,10],[3,6,5],[3,7,9],[4,5,10],[4,6,5],[5,7,8],[6,7,4],[8,3,8],[8,4,6]];
  const palette=['rgba(137,223,209,','rgba(125,182,220,','rgba(239,190,123,'];
  const bez=(a,b, bend, offset)=>{
    const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy),nx=-dy/(d||1),ny=dx/(d||1);
    const p=[a[0]+dx*.32+nx*bend,a[1]+dy*.32+ny*bend],q=[a[0]+dx*.68+nx*(bend+offset),a[1]+dy*.68+ny*(bend+offset)];
    ctx.beginPath();ctx.moveTo(...a);ctx.bezierCurveTo(...p,...q,...b);ctx.stroke()
  }
  ctx.lineCap='round';
  pairs.forEach(([i,j,count],idx)=>{
    let a=hubs[i],b=hubs[j], distance=Math.hypot(b[0]-a[0],b[1]-a[1]);
    let bend=(idx%3===0?-1:1)*(distance*.12+18);
    let col=palette[idx%5===0?2:idx%3===0?1:0];
    // Fine individual flows follow broad bundles.
    for(let k=0;k<count;k++){
      const aa=nodes[i][k%nodes[i].length],bb=nodes[j][Math.floor(rnd()*nodes[j].length)];
      ctx.lineWidth=.8+rnd()*.65;ctx.strokeStyle=col+(.10+rnd()*.18).toFixed(2)+')';
      bez(aa,bb,bend+(rnd()-.5)*32,(rnd()-.5)*28);
    }
    ctx.lineWidth=1.4+(count/12);ctx.strokeStyle=col+'.58)';bez(a,b,bend,0);
    ctx.lineWidth=.7;ctx.strokeStyle=col+'.85)';bez(a,b,bend-2,0);
  });
  nodes.forEach((cluster,i)=>{const [x,y]=hubs[i];let g=ctx.createRadialGradient(x,y,0,x,y,49);g.addColorStop(0,'rgba(133,223,211,.16)');g.addColorStop(1,'rgba(133,223,211,0)');ctx.fillStyle=g;ctx.fillRect(x-50,y-50,100,100);
    cluster.forEach(([a,b])=>{ctx.beginPath();ctx.arc(a,b,1.3+rnd()*1.1,0,Math.PI*2);ctx.fillStyle='rgba(180,222,220,.61)';ctx.fill()});
    ctx.strokeStyle='rgba(173,233,224,.32)';ctx.lineWidth=.8;ctx.beginPath();ctx.arc(x,y,11,0,Math.PI*2);ctx.stroke();
    ctx.strokeStyle='rgba(173,233,224,.13)';ctx.beginPath();ctx.arc(x,y,19,0,Math.PI*2);ctx.stroke();
    ctx.fillStyle=i===3||i===4?'#efc383':'#b7e9df';ctx.beginPath();ctx.arc(x,y,i===3?5:3.6,0,Math.PI*2);ctx.fill()
  });
}
window.addEventListener('DOMContentLoaded',()=>document.querySelectorAll('.flow-art').forEach(drawFlowArt));
