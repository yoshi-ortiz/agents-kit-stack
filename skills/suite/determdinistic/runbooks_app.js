const q=s=>document.querySelector(s);
const M0=JSON.parse(q('#model').textContent),C=__THEME__;
const KINDS=['nouls','text','recipe','prompt'];
const sum=(k,t)=>{t=(t||'').trim();return !t?'empty':k==='nouls'?t.replace(/\s+/g,' ').slice(0,60):t.split('\n').length+' lines'};
const isM=b=>!!b&&(b.type==='method'||b.type==='newmethod');
const targets=[];M0.runbooks.forEach(r=>r.methods.forEach(m=>targets.push([m.name+' ('+r.title+')',m.key])));
const mdef=(type,edit)=>({type,message0:'%1',args0:[edit?{type:'field_input',name:'N',text:'New method'}:{type:'field_label_serializable',name:'N'}],
message1:'%1',args1:[{type:'input_statement',name:'S',check:['section','link']}],previousStatement:'method',nextStatement:'method',style:'method_blocks',tooltip:'A method and its sections'});
Blockly.Extensions.register('hide_content',function(){this.getField('C').setVisible(false)});
Blockly.defineBlocksWithJsonArray([
{type:'runbook',message0:'%1',args0:[{type:'field_label_serializable',name:'T'}],message1:'%1',args1:[{type:'input_statement',name:'M',check:'method'}],style:'runbook_blocks',tooltip:'A runbook and its methods'},
mdef('method',false),mdef('newmethod',true),
{type:'section',message0:'%1  %2%3',args0:[{type:'field_label_serializable',name:'K'},{type:'field_label_serializable',name:'V'},{type:'field_label_serializable',name:'C',text:''}],previousStatement:['section','link'],nextStatement:['section','link'],style:'section_blocks',extensions:['hide_content'],tooltip:'Click to edit this section'},
{type:'handoff',message0:'hands off to %1',args0:[{type:'field_dropdown',name:'TO',options:()=>targets.length?targets:[['none','']]}],previousStatement:['section','link'],nextStatement:['section','link'],style:'link_blocks'}]);
const theme=(n,c)=>Blockly.Theme.defineTheme(n,{base:Blockly.Themes.Classic,
blockStyles:{runbook_blocks:{colourPrimary:c.runbook},method_blocks:{colourPrimary:c.method},section_blocks:{colourPrimary:c.section},link_blocks:{colourPrimary:c.link}},
componentStyles:{workspaceBackgroundColour:c.bg,flyoutBackgroundColour:c.bg,flyoutOpacity:1,scrollbarColour:c.grid,scrollbarOpacity:.6,insertionMarkerColour:c.link,insertionMarkerOpacity:.4},
fontStyle:{family:'"Helvetica Neue",Helvetica,Arial,sans-serif',weight:'bold',size:11}});
const T={light:theme('runbooks-light',C.light),dark:theme('runbooks-dark',C.dark)};
const isDark=()=>mode==='dark'||(mode==='auto'&&matchMedia('(prefers-color-scheme: dark)').matches);
const modes=['auto','light','dark'];let mode='auto';
try{const m=localStorage.getItem('runbooks-theme');if(modes.includes(m))mode=m}catch(e){}
let renderer='zelos';
try{const P=Blockly.utils.svgPaths;
class TC extends Blockly.zelos.ConstantProvider{constructor(){super();this.NOTCH_WIDTH=20;this.NOTCH_HEIGHT=9}
makeNotch(){const w=this.NOTCH_WIDTH,h=this.NOTCH_HEIGHT;return{type:this.SHAPES.NOTCH,width:w,height:h,pathLeft:P.line([P.point(w/2,h),P.point(w/2,-h)]),pathRight:P.line([P.point(-w/2,h),P.point(-w/2,-h)])}}}
class TR extends Blockly.zelos.Renderer{makeConstants_(){return new TC()}}
Blockly.blockRendering.register('runbooks',TR);renderer='runbooks'}catch(e){}
const chain=a=>a.reduceRight((acc,b)=>acc?{...b,next:{block:acc}}:b,null);
const inp=(n,a)=>a.length?{[n]:{block:chain(a)}}:{};
const sec=(k,v,id)=>({type:'section',...(id?{id}:{}),deletable:false,movable:false,fields:{K:k,V:sum(k,v),C:v}});
const toolbox={kind:'flyoutToolbox',contents:[{kind:'block',type:'newmethod',inputs:inp('S',KINDS.map(k=>sec(k,'')))},{kind:'block',type:'handoff'}]};
const ws=Blockly.inject(q('#flow'),{renderer,theme:isDark()?T.dark:T.light,sounds:false,trashcan:false,toolbox,
zoom:{controls:false,wheel:true,pinch:true,startScale:.9,maxScale:2.5,minScale:.2,scaleSpeed:1.15},
move:{scrollbars:true,drag:true,wheel:true},grid:{spacing:24,length:2,colour:C.light.grid,snap:false}});
const meth=m=>({type:m.new?'newmethod':'method',id:m.key,collapsed:true,fields:{N:m.new?m.name:m.name+(m.bad?'  (missing: '+m.bad+')':'')+(m.gone?'  (delete pending)':'')},
inputs:inp('S',m.sections.map(([k,v])=>sec(k,v,m.key+'::'+k)).concat(m.handoffs.map(h=>({type:'handoff',id:h.id,movable:false,fields:{TO:h.to}}))))});
const build=model=>({blocks:{languageVersion:0,blocks:model.runbooks.map((r,i)=>({type:'runbook',id:r.key,deletable:false,x:20+i*380,y:20,fields:{T:r.title+'  '+r.file},inputs:inp('M',r.methods.map(meth))}))
.concat((model.unplaced||[]).map((m,i)=>({...meth(m),x:20+i*380,y:640})))}});
const grouped=(fn,id)=>{const old=Blockly.Events.getGroup();Blockly.Events.setGroup(id||true);try{return fn()}finally{Blockly.Events.setGroup(old)}};
const known=new Map();
const rescan=()=>{known.clear();ws.getAllBlocks(false).filter(b=>b.type==='handoff').forEach(b=>{const p=b.getSurroundParent();if(isM(p))known.set(b.id,[p.id,b.getFieldValue('TO')])})};
const ub=q('#undo'),rb=q('#redo');
const stacks=()=>{ub.disabled=!ws.getUndoStack().length;rb.disabled=!ws.getRedoStack().length};
const load=state=>{Blockly.Events.disable();Blockly.serialization.workspaces.load(state,ws);Blockly.Events.enable();ws.clearUndo();rescan();stacks()};
ub.onclick=()=>ws.undo(false);rb.onclick=()=>ws.undo(true);
const markPending=ids=>ws.getAllBlocks(false).forEach(b=>{const on=ids.includes(b.id);b.getSvgRoot().classList.toggle('pending',on);b.setTooltip(on?'Not in the runbook yet: change the runbook to match this edit':'')});
const WS='runbooks-ws:'+M0.sha,LOG='runbooks-log';
let pending=[],saving=false,online=false,lastTasks=[],rowsSaved=0,diffs=0,botNote='',botWait=false,asking=false;
try{pending=JSON.parse(localStorage.getItem(LOG)||'[]')}catch(e){}
const keep=()=>{try{localStorage.setItem(LOG,JSON.stringify(pending));localStorage.setItem(WS,JSON.stringify(Blockly.serialization.workspaces.save(ws)))}catch(e){}};
const csv=a=>a.map(r=>r.map(c=>/[",\n]/.test(c)?'"'+c.replace(/"/g,'""')+'"':c).join(',')).join('\n');
const journey=()=>{const edits=rowsSaved+pending.length,li=document.querySelectorAll('#journey li');
const st=(i,state,text)=>{li[i].dataset.state=state;li[i].querySelector('span').textContent=text};
const done=online&&!pending.length;
st(0,edits?'done':'now',edits?edits+' rows of edits':'drag a block, edit a section or add a method');
st(1,!edits?'todo':done?'done':'now',!edits?'':done?'in rail/runbooks.flow.csv':'waiting for runbooks.py --serve');
st(2,!diffs&&!botNote?'todo':'now',botNote||(!edits?'':!diffs?'nothing for the bot to do':done?diffs+' tasks wait for the bot':'needs the saved log'));
q('#ask').disabled=!(done&&diffs>0&&!asking&&!botWait);
st(3,edits&&done&&!diffs?'done':'todo',!edits?'':diffs?diffs+' blocks still faded':'every edit is in the runbooks')};
const say=t=>{q('#saved').textContent=t};
const know=d=>{rowsSaved=d.rows;diffs=d.differs.length;journey()};
const saved=d=>{say('Saved to rail/runbooks.flow.csv, '+d.rows+' rows, '+d.differs.length+' blocks not in the runbooks yet.');know(d)};
const offline=()=>{markPending(pending.map(r=>r[2]));journey();say(location.protocol==='http:'?(pending.length?'Not saved to the repo yet: '+pending.length+' edits wait in this browser and are saved as soon as runbooks.py --serve is reachable.':'Waiting for runbooks.py --serve to save edits.'):'Open this page through runbooks.py --serve to save edits to the repo.')};
async function flush(reload){if(saving||!pending.length)return;saving=true;const rows=pending.slice();
try{const r=await fetch('/log',{method:'POST',headers:{'content-type':'text/csv'},body:csv(rows)});if(!r.ok)throw 0;const d=await r.json();
pending=pending.slice(rows.length);keep();online=true;lastTasks=d.tasks||[];if(reload){load(build(d.model))}markPending(d.differs);saved(d)}
catch(e){online=false;offline()}saving=false;if(pending.length&&online)flush()}
const row=(op,node,field,value)=>[new Date().toISOString(),op,node,field||'',value||''];
const emit=r=>{if(r.length){pending.push(...r);keep();journey();online?flush():offline()}};
const place=b=>{const p=b.getParent();
const rows=[p?(p.type==='runbook'?row('nest',b.id,p.id):row('reorder',b.id,p.id)):row('unnest',b.id,'')];
for(let n=b.getNextBlock();n;n=n.getNextBlock())rows.push(row('reorder',n.id,n.getPreviousBlock().id));return rows};
const syncHandoffs=ids=>{const rows=[];ids.forEach(id=>{const b=ws.getBlockById(id),old=known.get(id),p=b&&b.getSurroundParent();
const cur=b&&isM(p)?[p.id,b.getFieldValue('TO')]:null;
if(old&&(!cur||old[0]!==cur[0]||old[1]!==cur[1]))rows.push(row('del_edge',old[0],old[1]));
if(cur&&(!old||old[0]!==cur[0]||old[1]!==cur[1]))rows.push(row('add_edge',cur[0],cur[1]));
if(cur)known.set(id,cur);else known.delete(id)});return rows};
const sel=new Set();let gathering=false;
const paint=()=>ws.getAllBlocks(false).forEach(b=>b.getSvgRoot().classList.toggle('multi',sel.has(b.id)));
const gather=(b,group)=>{if(gathering||sel.size<2||!sel.has(b.id))return;gathering=true;let last=b;
grouped(()=>[...sel].filter(id=>id!==b.id).map(id=>ws.getBlockById(id)).filter(isM).forEach(m=>{m.unplug(true);last.nextConnection.connect(m.previousConnection);last=m}),group);gathering=false};
const dlg=q('#edit'),ev=q('#ev'),warn=q('#ew'),kv=q('#kv'),kvrows=q('#kvrows'),kvmsg=q('#kvmsg'),save=q('#es');let editing=null,orig='',warned=false,pairMode=false;
const owner=b=>b.getSurroundParent();
const content=b=>b.getFieldValue('C')||'';
const parsePairs=t=>t.split('\n').map(l=>l.match(/^\s*([^:]+?)\s*:\s*(.*)$/)).filter(Boolean).map(m=>[m[1],m[2]]);
const kvKeys=()=>[...kvrows.querySelectorAll('.kvrow')].map(r=>[r.querySelector('.kk').value.replace(/[:\n]/g,' ').replace(/\s+/g,' ').trim(),r.querySelector('.kvv').value.replace(/\s+/g,' ').trim()]);
const kvText=()=>kvKeys().filter(([k])=>k).map(([k,v])=>k+': '+v).join('\n');
const kvCheck=()=>{const ks=kvKeys().map(([k])=>k.toLowerCase());
const why=!ks.length?'Add at least one pair.':ks.includes('')?'Every pair needs a key.':new Set(ks).size<ks.length?'Each key may appear once.':'';
kvmsg.textContent=why;kvmsg.style.visibility=why?'visible':'hidden';save.disabled=!!why};
const kvRow=(k,v)=>{const d=document.createElement('div');d.className='kvrow';
d.innerHTML='<label>Key <input class="kk" maxlength="40" autocomplete="off"></label><label>Value <input class="kvv" maxlength="300" autocomplete="off"></label><button type="button" class="kvx">Remove</button>';
d.querySelector('.kk').value=k;d.querySelector('.kvv').value=v;d.querySelector('.kvx').onclick=()=>{d.remove();kvCheck()};d.querySelectorAll('input').forEach(i=>i.addEventListener('input',kvCheck));return d};
q('#kvadd').onclick=()=>{const r=kvRow('','');kvrows.appendChild(r);kvCheck();r.querySelector('.kk').focus()};
const current=()=>pairMode?kvText():ev.value;
const openEdit=b=>{editing=b;orig=content(b);warned=false;pairMode=b.getFieldValue('K')==='nouls';warn.style.visibility='hidden';
kv.hidden=!pairMode;ev.hidden=pairMode;q('#evl').hidden=pairMode;kvrows.replaceChildren();
if(pairMode){(parsePairs(orig).length?parsePairs(orig):[['Trigger',''],['Done when','']]).forEach(([k,v])=>kvrows.appendChild(kvRow(k,v)));kvCheck()}else{ev.value=orig;save.disabled=false}
q('#et').textContent=b.getFieldValue('K')+': '+(owner(b)?owner(b).getFieldValue('N'):'');dlg.showModal()};
const setSection=(b,v)=>grouped(()=>{b.setFieldValue(v,'C');b.setFieldValue(sum(b.getFieldValue('K'),v),'V')});
dlg.addEventListener('cancel',e=>{if(current()!==orig&&!warned){e.preventDefault();warned=true;warn.style.visibility='visible'}});
dlg.addEventListener('close',()=>{const b=editing,v=current();editing=null;if(dlg.returnValue==='save'&&b&&v!==orig)setSection(b,v);dlg.returnValue=''});
let last={id:'',t:0};
const click=id=>{const b=ws.getBlockById(id);if(!b)return;if(b.type==='section')return openEdit(b);
if(isM(b)){const now=Date.now();if(last.id===id&&now-last.t<450)b.setCollapsed(!b.isCollapsed());last={id,t:now}}};
let touchedM=new Set(),touchedH=new Set(),tm=0;
const schedule=()=>{clearTimeout(tm);tm=setTimeout(()=>{const rows=[...touchedM].flatMap(id=>{const x=ws.getBlockById(id);return isM(x)?place(x):[]}).concat(syncHandoffs([...touchedH]));
touchedM.clear();touchedH.clear();emit(rows)},60)};
ws.addChangeListener(e=>{const E=Blockly.Events;stacks();
if(e.type===E.CLICK){if(e.targetType==='block')click(e.blockId);else if(sel.size){sel.clear();paint()}return}
if(e.isUiEvent||![E.BLOCK_MOVE,E.BLOCK_CREATE,E.BLOCK_DELETE,E.BLOCK_CHANGE].includes(e.type))return;
const b=ws.getBlockById(e.blockId),t=(e.oldJson||e.json||{}).type||(b&&b.type);
if(e.type===E.BLOCK_CHANGE&&e.name==='C'&&b&&b.type==='section'){const o=owner(b);if(o)emit([row('set',o.id+'::'+b.getFieldValue('K'),b.getFieldValue('K'),e.newValue)]);return}
if(t==='handoff'){touchedH.add(e.blockId);schedule();return}
if(e.type===E.BLOCK_MOVE&&isM(b)){touchedM.add(b.id);schedule();gather(b,e.group);return}
if(e.type===E.BLOCK_CREATE&&(t==='newmethod'||t==='method')){emit([row('add_node',e.blockId,t==='newmethod'?'newmethod':'',t==='newmethod'&&b?b.getFieldValue('N'):'')]);touchedM.add(e.blockId);schedule();return}
if(e.type===E.BLOCK_DELETE&&(t==='method'||t==='newmethod')){emit([row('del_node',e.blockId)]);return}
if(e.type===E.BLOCK_CHANGE&&e.name==='N'&&t==='newmethod')emit([row('rename',e.blockId,'',e.newValue)])});
const flow=q('#flow'),mq=document.createElement('div');mq.id='marq';flow.appendChild(mq);let box0=null;
flow.addEventListener('pointerdown',e=>{const t=e.target;if(!e.shiftKey||e.button!==0||!t.closest||t.closest('.blocklyDraggable,.blocklyFlyout,.blocklyScrollbarHandle')||!t.closest('.blocklyWorkspace'))return;
e.preventDefault();e.stopPropagation();box0={x:e.clientX,y:e.clientY,r:flow.getBoundingClientRect()}},true);
document.addEventListener('pointermove',e=>{if(!box0)return;const l=Math.min(box0.x,e.clientX),t=Math.min(box0.y,e.clientY),w=Math.abs(e.clientX-box0.x),h=Math.abs(e.clientY-box0.y);
Object.assign(mq.style,{display:'block',left:l-box0.r.left+'px',top:t-box0.r.top+'px',width:w+'px',height:h+'px'});box0.rect=[l,t,l+w,t+h]});
document.addEventListener('pointerup',()=>{if(!box0)return;mq.style.display='none';
if(box0.rect){const[l,t,r,b]=box0.rect;sel.clear();ws.getAllBlocks(false).filter(x=>isM(x)||x.type==='handoff').forEach(x=>{const c=x.getSvgRoot().getBoundingClientRect();if(c.left<r&&c.right>l&&c.top<b&&c.bottom>t)sel.add(x.id)});paint()}box0=null});
document.addEventListener('keydown',e=>{if(e.target.closest&&e.target.closest('dialog,input,textarea'))return;
if((e.key==='Delete'||e.key==='Backspace')&&sel.size){e.preventDefault();e.stopPropagation();grouped(()=>[...sel].map(id=>ws.getBlockById(id)).filter(Boolean).forEach(b=>b.dispose(true)));sel.clear();paint()}
if(e.key==='Escape'&&sel.size){e.stopImmediatePropagation();sel.clear();paint()}},true);
const methodsOf=r=>{const o=[];for(let n=r.getInputTargetBlock('M');n;n=n.getNextBlock())o.push(n);return o};
const handoffs=m=>{const o=[];for(let n=m.getInputTargetBlock('S');n;n=n.getNextBlock())if(n.type==='handoff')o.push({id:n.id,to:n.getFieldValue('TO')});return o};
const TOOLS=[
{name:'list-runbooks',title:'List runbooks and methods',description:'Lists every runbook block with its methods in their current order, each hand-off, and whether the block is faded because the edit is not in the runbook yet.',annotations:{readOnlyHint:true},
run:()=>ws.getTopBlocks(true).filter(b=>b.type==='runbook').map(r=>({runbook:r.id,title:r.getFieldValue('T'),methods:methodsOf(r).map(m=>({id:m.id,name:m.getFieldValue('N'),handoffs:handoffs(m),notInRunbookYet:m.getSvgRoot().classList.contains('pending')}))}))},
{name:'get-runbook',title:'Read a runbook',description:'Returns the markdown source of one runbook, as compiled into this page.',
inputSchema:{type:'object',properties:{runbook:{type:'string',description:'A runbook id from list-runbooks, such as babysitter'}},required:['runbook']},annotations:{readOnlyHint:true,untrustedContentHint:true},
run:({runbook})=>{const p=document.querySelector('#'+CSS.escape(runbook)+' .p1 pre');if(!p)throw new Error('No runbook '+runbook);return p.textContent}},
{name:'get-pending-edits',title:'List edits the runbooks lack',description:'Lists the flow edits the runbooks do not match yet, as tasks naming the runbook line to change, and says whether edits are being saved.',annotations:{readOnlyHint:true,untrustedContentHint:true},
run:()=>({saved:online,waitingInBrowser:pending.length,tasks:lastTasks})},
{name:'move-method',title:'Move a method block',description:'Moves one method block into another runbook, or after another method, exactly as a drag in the flow would. The edit is logged, and the block stays faded until the runbook text matches.',
inputSchema:{type:'object',properties:{method:{type:'string',description:'Method id from list-runbooks'},runbook:{type:'string',description:'Runbook id to put it in, in first place. Give this or after.'},after:{type:'string',description:'Method id it should follow. Give this or runbook.'}},required:['method']},
run:({method,runbook,after})=>{const m=ws.getBlockById(method);if(!isM(m))throw new Error('No method '+method);
const t=after?ws.getBlockById(after):ws.getBlockById(runbook);if(!t||t===m||(after?!isM(t):t.type!=='runbook'))throw new Error('Give a runbook id, or the id of another method to follow');
grouped(()=>{m.unplug(true);(after?t.nextConnection:t.getInput('M').connection).connect(m.previousConnection)});return 'Moved '+method}},
{name:'edit-section',title:'Edit a method section',description:'Sets the expected content of one section of a method (nouls, text, recipe or prompt). The edit is logged, and the block stays faded until the runbook text matches.',
inputSchema:{type:'object',properties:{method:{type:'string',description:'Method id from list-runbooks'},section:{type:'string',enum:KINDS},text:{type:'string',description:'The full expected content of the section'}},required:['method','section','text']},
run:({method,section,text})=>{const m=ws.getBlockById(method);if(!isM(m))throw new Error('No method '+method);
let n=m.getInputTargetBlock('S');while(n&&!(n.type==='section'&&n.getFieldValue('K')===section))n=n.getNextBlock();
if(!n)throw new Error('No section '+section);setSection(n,String(text).slice(0,8000));return 'Edited '+section+' of '+method}}];
(async()=>{let d=null;
if(location.protocol==='http:'){try{const r=await fetch('/expected');if(r.ok)d=await r.json()}catch(e){}}
if(d){load(build(d.model));online=true;lastTasks=d.tasks||[];markPending(d.differs);saved(d);flush(true)}
else{let s=null;try{s=JSON.parse(localStorage.getItem(WS)||'null')}catch(e){}load(s||build(M0));offline()}})();
webmcp(TOOLS);
setInterval(async()=>{if(pending.length&&!online&&!saving&&location.protocol==='http:')flush(true);
if(botWait&&online){try{const d=await (await fetch('/expected')).json();markPending(d.differs);lastTasks=d.tasks||[];know(d);
if(!d.differs.length){botWait=false;botNote='The bot finished: every edit is in the runbooks. Reload to see the rebuilt page.';journey()}}catch(e){}}},4000);
q('#ask').onclick=async()=>{asking=true;botNote='Sending to the bot';journey();
try{const r=await fetch('/bot',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({action:'implement'})});const d=await r.json();
botWait=!!d.ok;botNote=d.ok?'Sent '+d.tasks+' tasks. Waiting for the bot to change the runbooks.':(d.reason||'The bot did not accept the request')}
catch(e){botNote='The runner did not answer'}asking=false;journey()};
const box=q('#flowbox'),fs=q('#fs');
const expand=on=>{box.classList.toggle('full',on);document.body.style.overflow=on?'hidden':'';
fs.textContent=on?'Close':'Expand';fs.setAttribute('aria-pressed',on);fs.setAttribute('aria-label',on?'Close the expanded flow':'Expand the flow to the full viewport');
Blockly.svgResize(ws)};
fs.onclick=()=>expand(!box.classList.contains('full'));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&box.classList.contains('full'))expand(false)});
const th=q('#theme');
const apply=()=>{if(mode==='auto')delete document.documentElement.dataset.theme;else document.documentElement.dataset.theme=mode;
th.textContent='Theme: '+mode;ws.setTheme(isDark()?T.dark:T.light)};apply();
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',apply);
th.onclick=()=>{mode=modes[(modes.indexOf(mode)+1)%3];try{localStorage.setItem('runbooks-theme',mode)}catch(e){}apply()};
document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=()=>{const t=q('#'+b.dataset.copy).textContent;
const done=()=>{b.textContent='Copied'};(navigator.clipboard?navigator.clipboard.writeText(t).then(done,()=>{}):Promise.resolve()).catch(()=>{})});
document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{const t=document.getElementById(a.getAttribute('href').slice(1));
if(t){expand(false);const d=t.querySelector('details');if(d)d.open=true}}));
