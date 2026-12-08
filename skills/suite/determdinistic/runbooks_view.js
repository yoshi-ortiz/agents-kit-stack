// The workbench: where you are, the building blocks, the audit report, the map and the inspector. The block model stays in app.js.
var shown='';
const node=(tag,cls,text,act)=>{const e=document.createElement(act?'button':tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;if(act){e.type='button';e.onclick=act}return e};
const slugT2=slugT,keyR=r=>r.type==='newrunbook'?slugT2(r.getFieldValue('T')):r.id;
const nameOf=b=>isR(b)?b.getFieldValue('T').split('  ')[0]:b.getFieldValue('N');
const books=()=>ws.getTopBlocks(true).filter(isR);
const allMethods=()=>books().flatMap(methodsOf).filter(m=>m.type==='method');  // drafts are not runbooks yet
const real=()=>books().filter(r=>r.type==='runbook');
const sections=m=>{const o={};for(let n=m.getInputTargetBlock('S');n;n=n.getNextBlock())if(n.type==='section')o[n.getFieldValue('K')]=n;return o};
const text=(m,k)=>{const s=sections(m)[k];return s?content(s).trim():''};
const noul=(m,key)=>{const p=parsePairs(text(m,'nouls')).find(([k])=>k.toLowerCase()===key.toLowerCase());return p&&p[1]?p[1]:''};
// a gate is hard when its fence is complete (an exit and a named hand-off); nothing here claims a hook runs it
const gateGaps=m=>{const c=text(m,'recipe');if(!c)return['no reciPY'];return[[noul(m,'Trigger'),'no trigger'],[/\b(stop|proceed)\s*\(/.test(c),'no stop or proceed'],[/\b(hand_to|proceed)\s*\(\s*["']/.test(c),'no named hand-off']].filter(([ok])=>!ok).map(x=>x[1])};
const group=(title,count,kids,open)=>{const d=node('details','group'),s=node('summary','',title+' '+count);d.append(s,...kids);d.open=!!open;return d};
const item=(label,m,title)=>{const b=node('span','item',label,m?()=>go((isM(m)?'m:':'r:')+m.id):null);b.title=title||label;return b};
const blockGroups=()=>{const ms=allMethods(),nouls=['Trigger','Done when'].map(k=>group(k,'',ms.filter(m=>noul(m,k)).map(m=>item(noul(m,k),m,nameOf(m)+': '+noul(m,k)))));
const hard=ms.filter(m=>!gateGaps(m).length),inc=ms.filter(m=>gateGaps(m).length);
return[group('Nouls',ms.filter(m=>noul(m,'Trigger')).length+ms.filter(m=>noul(m,'Done when')).length,nouls),
group('Skills',(M0.skills||[]).length,(M0.skills||[]).map(s=>item(s))),
group('Runbooks',real().length,real().map(r=>item(nameOf(r),r))),
group('Gates',ms.length,[group('Hard',hard.length,hard.map(m=>item(nameOf(m),m))),group('Incomplete',inc.length,inc.map(m=>item(nameOf(m),m,nameOf(m)+': '+gateGaps(m).join(', '))))])]};
const report=()=>{const rows=allMethods().map(m=>{const t=!!noul(m,'Trigger'),d=!!noul(m,'Done when'),g=gateGaps(m),h=handoffs(m).length;return{m,t,d,g,h,score:(!t)+(!d)+(g.length>0)+(!h)}}).sort((a,b)=>b.score-a.score);
const table=document.createElement('table');const tr=(cells,tag)=>{const r=table.insertRow();cells.forEach(c=>{const x=document.createElement(tag||'td');if(c instanceof Node)x.append(c);else x.textContent=c;r.append(x)});return r};
tr(['Method','Runbook','Trigger','Done when','Gate','Hand-off'],'th');
const mark=(ok,no)=>node('span',ok?'yes':'no',ok?'✓':no);
rows.forEach(x=>tr([node('span','',nameOf(x.m),()=>go('m:'+x.m.id)),nameOf(x.m.getRootBlock()),mark(x.t,'missing'),mark(x.d,'missing'),mark(!x.g.length,x.g.join(', ')),mark(x.h,'none')]));
const clean=rows.filter(x=>!x.score).length,prev=q('#audit details'),open=!!(prev&&prev.open);
q('#audit').replaceChildren(group('Building blocks overview','',blockGroups(),open),
node('p','src',clean+' of '+rows.length+' methods pass all four checks. '+rows.filter(x=>!x.g.length).length+' gates are complete; none is run by a hook.'),table)};
// camera:start
const world=q('#world'),svg=q('#canvas'),cam={x:0,y:0,k:.6},KMIN=.25,KMAX=1.6;let placedOnce=false,boxes=new Map();
const apply2=()=>{world.setAttribute('transform',`translate(${cam.x},${cam.y}) scale(${cam.k})`);q('#dots').setAttribute('patternTransform',`translate(${cam.x},${cam.y}) scale(${cam.k})`);q('#zpct').textContent=Math.round(cam.k*100)+'%'};
const zoomAt=(px,py,k)=>{k=Math.max(KMIN,Math.min(KMAX,k));cam.x=px-(px-cam.x)*k/cam.k;cam.y=py-(py-cam.y)*k/cam.k;cam.k=k;apply2()};
const mid=()=>{const r=svg.getBoundingClientRect();return[(r.width-(q('#toc').offsetWidth||0))/2,r.height/2,r]};
const fitMap=()=>{const L=LAY.flow.map(k=>boxes.get(k)).filter(Boolean),list=L.length?L:[...boxes.values()];if(!list.length)return;const[cx,cy,r]=mid();
const x0=Math.min(...list.map(b=>b.x))-220,x1=Math.max(...list.map(b=>b.x+b.w))+220,y0=Math.min(...list.map(b=>b.y))-90,y1=Math.max(...list.map(b=>b.y+b.h))+90;
cam.k=Math.max(KMIN,Math.min(1,cx*2/(x1-x0),r.height/(y1-y0)));cam.x=cx-(x0+x1)/2*cam.k;cam.y=cy-(y0+y1)/2*cam.k;apply2()};
const reveal=key=>{const b=boxes.get(key);if(!b)return;const[cx,cy,r]=mid(),sx=b.x*cam.k+cam.x,sy=b.y*cam.k+cam.y;
if(sx<0||sy<0||sx+b.w*cam.k>cx*2||sy+b.h*cam.k>r.height){cam.x=cx-(b.x+b.w/2)*cam.k;cam.y=cy-(b.y+b.h/2)*cam.k;apply2()}};  // pan only when it is off screen; the scale is yours
svg.addEventListener('wheel',e=>{e.preventDefault();const r=svg.getBoundingClientRect();
if(e.ctrlKey||e.metaKey)zoomAt(e.clientX-r.left,e.clientY-r.top,cam.k*Math.exp(-Math.max(-25,Math.min(25,e.deltaY))*.008));else{cam.x-=e.deltaX;cam.y-=e.deltaY;apply2()}},{passive:false});
let drag=null,dragged=false;
svg.addEventListener('pointerdown',e=>{drag={x:e.clientX-cam.x,y:e.clientY-cam.y,x0:e.clientX,y0:e.clientY};dragged=false});
addEventListener('pointermove',e=>{if(!drag)return;if(!dragged&&Math.hypot(e.clientX-drag.x0,e.clientY-drag.y0)<5)return;dragged=true;cam.x=e.clientX-drag.x;cam.y=e.clientY-drag.y;apply2()});
addEventListener('pointerup',()=>{drag=null});
q('#zin').onclick=()=>{const[x,y]=mid();zoomAt(x,y,cam.k*1.25)};q('#zout').onclick=()=>{const[x,y]=mid();zoomAt(x,y,cam.k/1.25)};q('#home').onclick=fitMap;
// camera:end
const infinity=(p,n,half)=>{const lobe=Math.abs(p.x-n.x)<40,side=p.x<half?-1:1,dir=n.x>p.x?1:-1;
const P0=[lobe?(side<0?p.x:p.x+p.w):(dir>0?p.x+p.w:p.x),p.y+p.h/2],P3=[lobe?(side<0?n.x:n.x+n.w):(dir>0?n.x:n.x+n.w),n.y+n.h/2],k=lobe?200:260;
const P1=[P0[0]+(lobe?side:dir)*k,P0[1]],P2=[P3[0]+(lobe?side:-dir)*k,P3[1]],t=lobe?.5:.3,u=1-t,at=i=>u*u*u*P0[i]+3*u*u*t*P1[i]+3*u*t*t*P2[i]+t*t*t*P3[i],back=lobe?side:-dir;
return{d:`M${P0} C${P1} ${P2} ${P3}`,mid:[at(0),at(1)],head:[P3[0],P3[1],P3[0]+back*16,P3[1]-8,P3[0]+back*16,P3[1]+8]}};
const press=(g,fn)=>{g.addEventListener('click',e=>{e.stopPropagation();if(!dragged)fn(e)});g.addEventListener('keydown',e=>{if(e.key==='Enter')fn(e)})};
const drawMap=()=>{boxes=new Map();const placed=[],right=Math.max(0,...Object.values(LAY.pos).map(p=>p[0]))+300;let spare=60;
books().map(r=>{const k=keyR(r),p=LAY.pos[k]||[right,spare],h=40+methodsOf(r).length*24+8;if(!LAY.pos[k])spare+=h+30;return{r,k,x:p[0],y:p[1],w:230,h,free:!LAY.pos[k]}}).sort((a,b)=>a.free-b.free||a.y-b.y).forEach(b=>{let hit;
while(b.free&&(hit=placed.find(o=>b.x<o.x+o.w+20&&o.x<b.x+b.w+20&&b.y<o.y+o.h+24&&o.y<b.y+b.h+24)))b.y=hit.y+hit.h+24;placed.push(b);boxes.set(b.k,b)});
world.replaceChildren();const zones={};Object.entries(LAY.zone||{}).forEach(([k,z])=>{if(boxes.has(k))(zones[z]=zones[z]||[]).push(boxes.get(k))});
Object.entries(zones).forEach(([z,l])=>{const pad=z==='loop'?80:24,x=Math.min(...l.map(b=>b.x))-pad,y=Math.min(...l.map(b=>b.y))-44,g=el('g',{class:'zone'});
g.append(el('rect',{x,y,width:Math.max(...l.map(b=>b.x+b.w))+pad-x,height:Math.max(...l.map(b=>b.y+b.h))+24-y,rx:24}),el('text',{x:x+18,y:y+26},z.toUpperCase()));world.append(g)});
const xs=LAY.flow.map(k=>boxes.get(k)).filter(Boolean).map(b=>b.x),half=(Math.min(...xs)+Math.max(...xs))/2;
LAY.flow.forEach((k,i)=>{const a=boxes.get(k),b=boxes.get(LAY.flow[(i+1)%LAY.flow.length]);if(!a||!b)return;
const ok=methodsOf(a.r).some(m=>handoffs(m).some(h=>{const t=ws.getBlockById(h.to);return t&&t.getRootBlock()===b.r})),f=infinity(a,b,half),[cx,cy]=f.mid;
world.append(el('path',{class:'edge'+(ok?'':' missing'),d:f.d}),el('polygon',{points:f.head.join(','),fill:'var(--acc)'}));
const m=methodsOf(b.r)[0],g=el('g',{class:'gate',role:'button',tabindex:0,'aria-label':'Gate into '+b.k});g.append(el('title',{},(ok?'Hand-off':'No hand-off written')+' into '+nameOf(b.r)),el('path',{d:`M${cx},${cy-18}l18,18l-18,18l-18,-18z`}),el('text',{x:cx,y:cy+6,'text-anchor':'middle'},ok?'→':'?'));
if(m)press(g,()=>go('m:'+m.id));world.append(g)});
boxes.forEach(b=>{const draft=b.r.type!=='runbook',g=el('g',{class:'mc'+(draft?' draft':''),role:'button',tabindex:0,'aria-label':'Open '+nameOf(b.r),'data-r':b.r.id});
g.append(el('rect',{class:'box',x:b.x,y:b.y,width:b.w,height:b.h,rx:12}),el('text',{class:'name',x:b.x+14,y:b.y+26},nameOf(b.r)));
methodsOf(b.r).forEach((m,i)=>{const y=b.y+38+i*24,n=nameOf(m),pill=el('rect',{class:'pill'+(m.id===shown?' on':''),x:b.x+8,y,width:b.w-16,height:21,rx:6,'data-m':m.id});g.append(pill,el('text',{class:'sub',x:b.x+16,y:y+15},n.length>26?n.slice(0,25)+'…':n))});
press(g,e=>{if(e.shiftKey||e.target.dataset.plus)return;const id=e.target.dataset&&e.target.dataset.m;go(id?'m:'+id:'r:'+b.r.id)});world.append(g)});apply2();window.afterDraw?.()};
const toc=()=>{const t=q('#toc'),by={},seen=new Set();Object.entries(LAY.zone||{}).forEach(([k,z])=>{const r=books().find(b=>keyR(b)===k);if(r){(by[z]=by[z]||[]).push(r);seen.add(r.id)}});
const rest=books().filter(r=>!seen.has(r.id));if(rest.length)by.drafts=rest;t.replaceChildren();
['loop','rails','pit stop','tools','drafts'].filter(z=>by[z]).forEach(z=>{t.append(node('h3','',z));by[z].forEach(r=>t.append(item(nameOf(r),r)))})};
const rail=()=>{const open=[...q('#rail').querySelectorAll('details')].map(d=>d.open),next=blockGroups();q('#rail').replaceChildren(node('h3','','building blocks'),...next);
q('#rail').querySelectorAll('details').forEach((d,i)=>{d.open=!!open[i]})};
// the inspector: nouls lead in and out, one prompt box holds prose, csv or reciPY
const view=q('#view'),crumbs=q('#crumbs'),MODES=[['text','Prose'],['prompt','CSV'],['recipe','reciPY']];let promptMode='text',dirty=false;
function lens(id){const m=ws.getBlockById(id);if(!isM(m))return;shown=id;dirty=false;const s=sections(m);q('#hint').hidden=true;view.hidden=false;
const prev=ws.getAllBlocks(false).filter(h=>h.type==='handoff'&&h.getFieldValue('TO')===id).map(h=>h.getSurroundParent()).filter(isM),next=handoffs(m).map(h=>ws.getBlockById(h.to)).filter(isM);
const chips=(label,list)=>{const d=node('div','chips');d.append(node('span','lab',label));if(!list.length)d.append(node('span','none','nothing written'));list.forEach(x=>d.append(node('span','chip',nameOf(x),()=>go('m:'+x.id))));return d};
const io=key=>{const wrap=node('div',''),c=node('div','part',undefined,()=>{const a=document.createElement('textarea');a.className='noul';a.value=noul(m,key);a.setAttribute('aria-label',key);
const ok=node('span','','Save',()=>send([['set_noul',{method:id,field:key,value:a.value.replace(/\n/g,' ')}]]));
a.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();ok.click()}if(e.key==='Escape'){e.stopPropagation();lens(id)}};wrap.replaceChildren(node('span','lab',key),a,ok);a.focus()});
c.append(node('span','lab',key),node('span','say',noul(m,key)||'missing'));wrap.append(c);return wrap};
const bar=node('div','modebar'),box=document.createElement('textarea'),note=node('p','src'),save2=node('span','','Save',()=>{dirty=false;send([['set_section',{method:id,kind:promptMode,value:box.value}]])});
box.id='prompt';box.spellcheck=false;box.setAttribute('aria-label','Prompt');
const shownText=()=>{const t=s[promptMode]?content(s[promptMode]):'';return promptMode==='text'?t.split(/\n\s*\n/).filter(p=>!/^\W*(Trigger|Done when)\b|^(Hands to|Helper)/i.test(p)).join('\n\n'):t};
const fill=()=>{box.value=shownText();dirty=false;save2.disabled=true;[...bar.children].forEach(b=>b.setAttribute('aria-pressed',b.dataset.k===promptMode));
note.textContent='Save writes the runbook file.'};
MODES.forEach(([k,label])=>{const b=node('span','',label,()=>{if(dirty){note.textContent='Save or undo your text before switching.';return}promptMode=k;fill()});b.dataset.k=k;bar.append(b)});
box.oninput=()=>{dirty=box.value!==shownText();save2.disabled=!dirty};fill();
const gaps=gateGaps(m);
view.replaceChildren(node('h2','',nameOf(m)),chips('comes from',prev),io('Trigger'),bar,box,save2,note,node('p',gaps.length?'no':'yes',gaps.length?'Gate incomplete: '+gaps.join(', '):'Gate complete, not run by a hook.'),io('Done when'),chips('hands to',next))}
// one function renders a place; go() records it, so Back and Forward replay the same function
const app=q('#app');let canvasMode='map';
const show=(h,was)=>{if(dlg.open)dlg.close('cancel');const b=h.length>2&&h[1]===':'&&ws.getBlockById(h.slice(2));
const mode=h==='blocks'?'blocks':h==='map'?'map':b?was||canvasMode:'report';app.dataset.mode=mode;if(mode!=='report')canvasMode=mode;
if(b&&isM(b))lens(b.id);else{shown='';view.hidden=true;q('#hint').hidden=false}
const trail=[];if(b){const r=isM(b)?b.getRootBlock():b;if(isR(r))trail.push([nameOf(r),'r:'+r.id]);if(isM(b))trail.push([nameOf(b),h])}
crumbs.replaceChildren(...trail.flatMap(([t,to],i)=>[...(i?[node('span','sep','/')]:[]),node('span','crumb',t,()=>go(to))]));
document.querySelectorAll('[data-go]').forEach(x=>x.toggleAttribute('aria-current',x.dataset.go===(mode==='report'?'':mode)));
if(mode==='report')report();
if(mode==='map'){drawMap();toc();if(!placedOnce&&boxes.size){placedOnce=true;fitMap()}if(b){const r=isM(b)?b.getRootBlock():b;reveal(keyR(r));if(isR(b))world.querySelector(`[data-r="${CSS.escape(b.id)}"]`)?.classList.add('on')}}
if(mode==='blocks'){Blockly.svgResize(ws);ws.getFlyout().setContainerVisible(q('#add').getAttribute('aria-pressed')==='true');if(b)ws.centerOnBlock(b.id)}};
const here=()=>decodeURIComponent(location.hash.slice(1));
const go=h=>{const moved=here()!==h;show(h);if(moved)history.pushState({mode:app.dataset.mode},'',h?'#'+encodeURIComponent(h):location.pathname)};
addEventListener('popstate',e=>show(here(),e.state&&e.state.mode));
q('#back').onclick=()=>history.back();q('#fwd').onclick=()=>history.forward();
document.querySelectorAll('[data-go]').forEach(x=>x.onclick=()=>go(x.dataset.go));
const find=q('#find');find.addEventListener('input',()=>find.setCustomValidity(''));
find.addEventListener('keydown',e=>{if(e.key!=='Enter')return;const t=find.value.trim().toLowerCase();if(!t)return;
const b=books().find(x=>nameOf(x).toLowerCase().includes(t))||allMethods().find(x=>nameOf(x).toLowerCase().includes(t));find.setCustomValidity(b?'':'Nothing matches');if(!b)return find.reportValidity();go((isM(b)?'m:':'r:')+b.id)});
const problems=()=>{const list=q('#probs');list.replaceChildren(...allMethods().filter(m=>bad.get(m.id)).map(m=>item(nameOf(m)+': '+bad.get(m.id),m)));q('[data-tab=probs]').textContent='Problems '+list.children.length};
const tasks=()=>{q('#tasks').replaceChildren(...lastTasks.map(t=>node('p','',typeof t==='string'?t:JSON.stringify(t))));q('[data-tab=pend]').textContent='Pending '+diffs};
document.querySelectorAll('[data-tab]').forEach(t=>t.onclick=()=>{const open=t.getAttribute('aria-selected')!=='true';document.querySelectorAll('[data-tab]').forEach(x=>x.setAttribute('aria-selected',x===t&&open));
document.querySelectorAll('.tabpane').forEach(p=>p.hidden=!(open&&p.id==='tab-'+t.dataset.tab));Blockly.svgResize(ws)});
let queued=0;const refresh=()=>{cancelAnimationFrame(queued);queued=requestAnimationFrame(()=>{rail();problems();tasks();const mode=app.dataset.mode;
if(mode==='report')report();if(mode==='map'){drawMap();toc()}if(shown&&!dlg.open&&!dirty)lens(shown)})};
ws.addChangeListener(e=>{if(!e.isUiEvent)refresh()});
let first=true;new MutationObserver(()=>{refresh();if(first&&books().length){first=false;setTimeout(()=>show(here()),60)}}).observe(q('#saved'),{childList:true});
app.dataset.mode='report';show(here());refresh();
dlg.addEventListener('keydown',e=>{if(e.key!=='Escape')return;e.preventDefault();e.stopPropagation();if(current()!==orig&&!warned){warned=true;warn.style.visibility='visible'}else dlg.close('cancel')});
addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key==='k'){e.preventDefault();find.focus()}});
q('#add').onclick=()=>{const on=q('#add').getAttribute('aria-pressed')!=='true';q('#add').setAttribute('aria-pressed',on);ws.getFlyout().setContainerVisible(on)};
