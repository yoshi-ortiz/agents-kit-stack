// Direct editing on the map. Every gesture is one command (runbooks_cmd.py), the same ones an agent calls over MCP.
const mapEl=q('#map'),msg=q('#msg'),menu=q('#menu'),G=20;
let grid=true;try{grid=localStorage.getItem('runbooks-grid')!=='off'}catch(e){}
const setGrid=on=>{grid=on;q('#gridrect').style.display=on?'':'none';q('#grid').setAttribute('aria-pressed',on);try{localStorage.setItem('runbooks-grid',on?'on':'off')}catch(e){}};
q('#grid').onclick=()=>setGrid(!grid);setGrid(grid);
const snap=v=>grid?Math.round(v/G)*G:Math.round(v);
const tell=(t,yes)=>{msg.hidden=!t;msg.replaceChildren(node('span','',t||''));if(yes)msg.append(node('span','',"Delete",()=>{msg.hidden=true;yes()}),node('span','',"Cancel",()=>{msg.hidden=true}))};
let busy=false;
const send=async(list,then)=>{if(busy)return;busy=true;let d={ok:false,reason:'Open this page through runbooks.py --serve to edit.'};
try{for(const[cmd,args]of list){const r=await fetch('/cmd',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({cmd,args:args||{},base:cmd==='undo'||cmd==='redo'?{}:revs})});d=await r.json();if(!d.ok)break;await sync()}}catch(e){}
busy=false;if(!d.ok)return tell('Not changed: '+d.reason);
try{sessionStorage.setItem('cam',JSON.stringify(cam))}catch(e){}
if(then!==undefined)history.replaceState({mode:app.dataset.mode},'',then?'#'+encodeURIComponent(then):location.pathname);location.reload()};
try{const c=JSON.parse(sessionStorage.getItem('cam')||'null');if(c){Object.assign(cam,c);placedOnce=true;sessionStorage.removeItem('cam')}}catch(e){}
// ids: a runbook block's id is its key, a method block's id is runbook--method
const slugN=n=>n.toLowerCase().replace(/[^\w\s-]/g,'').trim().replace(/\s+/g,'-');
const toWorld=e=>{const r=svg.getBoundingClientRect();return{x:(e.clientX-r.left-cam.x)/cam.k,y:(e.clientY-r.top-cam.y)/cam.k}};
const under=e=>{const el0=document.elementFromPoint(e.clientX,e.clientY),g=el0&&el0.closest&&el0.closest('[data-r]');return{m:el0&&el0.dataset&&el0.dataset.m,r:g&&g.dataset.r,el:el0}};
// one inline text field for every rename and create
const ask=(x,y,value,done)=>{const i=document.createElement('input'),r=mapEl.getBoundingClientRect();i.id='ask-name';i.value=value;i.setAttribute('aria-label','Name');i.style.left=Math.max(8,x-r.left)+'px';i.style.top=Math.max(8,y-r.top)+'px';
let over=false;const end=ok=>{if(over)return;over=true;const v=i.value.trim();i.remove();if(ok&&v&&v!==value)done(v)};
i.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')end(true);if(e.key==='Escape')end(false)};i.onblur=()=>end(false);mapEl.append(i);i.focus();i.select()};
const renameR=(key,x,y)=>{const b=ws.getBlockById(key);if(b)ask(x,y,nameOf(b),v=>send([['rename_runbook',{runbook:key,title:v}]]))};
const renameM=(id,x,y)=>{const m=ws.getBlockById(id);if(m)ask(x,y,nameOf(m),v=>send([['rename_method',{method:id,name:v}]],'m:'+id.split('--')[0]+'--'+slugN(v)))};
const addMethod=(key,x,y)=>ask(x,y,'',v=>send([['create_method',{runbook:key,name:v}]],'m:'+key+'--'+slugN(v)));
const addRunbook=(x,y,w)=>ask(x,y,'',v=>send([['create_runbook',{title:v}],['place',{items:[{runbook:slugN(v),x:snap(w.x),y:snap(w.y),zone:zoneAt(w.x,w.y)||''}]}]],'r:'+slugN(v)));
const picked=new Set();let arrow=null;
const zoneAt=(x,y)=>[...world.querySelectorAll('.zone')].map(g=>[g.querySelector('text').textContent.toLowerCase(),g.querySelector('rect').getBBox()]).filter(([,b])=>x>=b.x&&x<=b.x+b.width&&y>=b.y&&y<=b.y+b.height).map(([z])=>z)[0];
const removeSelected=()=>{if(arrow){const[a,b]=arrow;return send([['unlink',{method:a,to:b}]])}
if(picked.size){const l=[...picked];return tell('Delete '+l.length+' runbook file(s): '+l.join(', ')+'? Undo brings them back.',()=>send(l.map(k=>['delete_runbook',{runbook:k}]),'map'))}
if(shown)return tell('Delete the method '+nameOf(ws.getBlockById(shown))+'? Undo brings it back.',()=>send([['delete_method',{method:shown}]],'map'))};
const placeCards=(keys,dx,dy)=>send([['place',{items:keys.map(k=>{const b=boxes.get(k),x=snap(b.x+dx),y=snap(b.y+dy),z=zoneAt(x+b.w/2,y+b.h/2);return z?{runbook:k,x,y,zone:z}:{runbook:k,x,y}})}]]);
// drag: a card moves, a row moves a method, the dot adds a hand-off, an arrowhead retargets one, Shift on empty space selects
let act=null,lastTap={k:'',t:0};
mapEl.addEventListener('pointerdown',e=>{menu.hidden=true;if(e.button!==0||e.target.closest('#toc,#zoombar,#menu,#msg,input'))return;
const t=e.target,w=toWorld(e),card=t.closest('[data-r]');
const kind=t.dataset.plus?null:t.dataset.link?'link':t.dataset.head?'head':t.dataset.m?'row':card?'card':e.shiftKey?'box':null;
if(!kind)return;e.stopPropagation();dragged=false;
const key=card&&card.dataset.r;act={kind,x:e.clientX,y:e.clientY,w,key,m:t.dataset.m||t.dataset.link,g:card,moved:false};
if(kind==='card'&&e.shiftKey){picked.has(key)?picked.delete(key):picked.add(key);mark()}},true);
addEventListener('pointermove',e=>{if(!act)return;if(!act.moved&&Math.hypot(e.clientX-act.x,e.clientY-act.y)<5)return;act.moved=true;dragged=true;
const w=toWorld(e),dx=w.x-act.w.x,dy=w.y-act.w.y;
if(act.kind==='card'){const keys=picked.has(act.key)?[...picked]:[act.key];keys.forEach(k=>world.querySelector(`[data-r="${CSS.escape(k)}"]`)?.setAttribute('transform',`translate(${dx},${dy})`));return}
let line=world.querySelector('.drag');if(!line){line=el(act.kind==='box'?'rect':'line',{class:'drag'});world.append(line)}
if(act.kind==='box'){const a=act.w;[['x',Math.min(a.x,w.x)],['y',Math.min(a.y,w.y)],['width',Math.abs(dx)],['height',Math.abs(dy)]].forEach(([k,v])=>line.setAttribute(k,v))}
else[['x1',act.w.x],['y1',act.w.y],['x2',w.x],['y2',w.y]].forEach(([k,v])=>line.setAttribute(k,v))});
addEventListener('pointerup',e=>{const a=act;act=null;if(!a)return;const line=world.querySelector('.drag');if(line)line.remove();const w=toWorld(e);
if(!a.moved){const id=a.kind==='row'?a.m:a.kind==='card'?a.key:'',now=Date.now();if(!id)return;
if(lastTap.k===id&&now-lastTap.t<450){lastTap={k:'',t:0};a.kind==='row'?renameM(id,e.clientX,e.clientY):renameR(id,e.clientX,e.clientY)}else lastTap={k:id,t:now};return}
const to=under(e);
if(a.kind==='card')placeCards(picked.has(a.key)?[...picked]:[a.key],w.x-a.w.x,w.y-a.w.y);
if(a.kind==='row'&&to.r&&to.m!==a.m){const list=methodsOf(ws.getBlockById(to.r)).map(m=>m.id).filter(id=>id!==a.m),title=!to.m&&w.y<boxes.get(to.r).y+36;
send([['move_method',{method:a.m,runbook:to.r,after:to.m||(title?'':list[list.length-1]||'')}]],'m:'+to.r+'--'+a.m.split('--')[1])}
if(a.kind==='link'&&to.m&&to.m!==a.m)send([['link',{method:a.m,to:to.m}]]);
if(a.kind==='head'&&to.m&&arrow&&to.m!==arrow[1])send([['retarget',{method:arrow[0],old:arrow[1],to:to.m}]]);
if(a.kind==='box'){picked.clear();boxes.forEach((b,k)=>{if(b.x<Math.max(a.w.x,w.x)&&b.x+b.w>Math.min(a.w.x,w.x)&&b.y<Math.max(a.w.y,w.y)&&b.y+b.h>Math.min(a.w.y,w.y))picked.add(k)});mark()}});
mapEl.addEventListener('dblclick',e=>{if(!e.target.closest('svg')||e.target.closest('[data-r],.gate,.hand'))return;addRunbook(e.clientX,e.clientY,toWorld(e))});
const mark=()=>world.querySelectorAll('.mc').forEach(g=>g.classList.toggle('picked',picked.has(g.dataset.r)));
const pillOf=id=>world.querySelector(`.pill[data-m="${CSS.escape(id)}"]`);
// after every redraw: the + on each card, and the selected method's hand-offs with their handles
window.afterDraw=()=>{mark();boxes.forEach((b,k)=>{const g=world.querySelector(`[data-r="${CSS.escape(k)}"]`);if(!g)return;const plus=el('text',{class:'plus',x:b.x+b.w-18,y:b.y+26,'data-plus':k},'+');
plus.addEventListener('click',e=>{e.stopPropagation();addMethod(k,e.clientX,e.clientY)});g.append(plus)});
const from=shown&&pillOf(shown);if(!from)return;const a=from.getBBox();
handoffs(ws.getBlockById(shown)).forEach(h=>{const t=pillOf(h.to);if(!t)return;const b=t.getBBox(),on=arrow&&arrow[0]===shown&&arrow[1]===h.to,x2=b.x,y2=b.y+b.height/2;
const p=el('path',{class:'hand'+(on?' on':''),d:`M${a.x+a.width},${a.y+a.height/2} C${a.x+a.width+90},${a.y} ${x2-90},${y2} ${x2},${y2}`});
p.addEventListener('click',e=>{e.stopPropagation();arrow=[shown,h.to];drawMap()});world.append(p,el('circle',{class:'hand-head',cx:x2,cy:y2,r:on?9:5,...(on?{'data-head':'1'}:{})}))});
world.append(el('circle',{class:'link-dot',cx:a.x+a.width,cy:a.y+a.height/2,r:8,'data-link':shown}))};
mapEl.addEventListener('contextmenu',e=>{const g=e.target.closest('[data-r]');if(!g)return;e.preventDefault();const k=g.dataset.r,m=e.target.dataset.m,r=mapEl.getBoundingClientRect(),x=e.clientX,y=e.clientY;
const items=m?[['Rename',()=>renameM(m,x,y)],['Delete',()=>tell('Delete the method '+nameOf(ws.getBlockById(m))+'?',()=>send([['delete_method',{method:m}]],'map'))]]
:[['Rename',()=>renameR(k,x,y)],['Add method',()=>addMethod(k,x,y)],['Reset position',()=>send([['place',{items:[{runbook:k,x:null}]}]])],['Delete',()=>{picked.clear();picked.add(k);removeSelected()}]];
menu.replaceChildren(...items.map(([t,f])=>node('span','item',t,()=>{menu.hidden=true;f()})));menu.style.left=x-r.left+'px';menu.style.top=y-r.top+'px';menu.hidden=false});
addEventListener('keydown',e=>{if(e.target.closest&&e.target.closest('input,textarea,dialog'))return;
if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'){e.preventDefault();e.stopImmediatePropagation();return send([[e.shiftKey?'redo':'undo']])}
if(app.dataset.mode!=='map')return;
if(e.key==='Escape'){picked.clear();arrow=null;menu.hidden=true;tell('');drawMap()}
if(e.key==='Delete'||e.key==='Backspace'){e.preventDefault();removeSelected()}
const mid0=()=>{const r=svg.getBoundingClientRect();return[r.left+r.width/3,r.top+80]};
if(e.key==='F2'){if(shown)renameM(shown,...mid0());else if(picked.size===1)renameR([...picked][0],...mid0())}
const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];if(d&&picked.size){e.preventDefault();placeCards([...picked],d[0]*G,d[1]*G)}},true);
q('#cundo').onclick=()=>send([['undo']]);q('#credo').onclick=()=>send([['redo']]);
