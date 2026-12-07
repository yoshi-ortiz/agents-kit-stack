window.webmcp=window.webmcp||function(tools){
const mc=document.modelContext||navigator.modelContext;
if(!mc||typeof mc.registerTool!=='function')return Promise.resolve(false);
const ac=new AbortController();addEventListener('pagehide',()=>ac.abort());
const text=r=>({content:[{type:'text',text:typeof r==='string'?r:JSON.stringify(r)}]});
const ok=t=>/^[A-Za-z0-9_.-]{1,128}$/.test(t.name)&&!!t.description&&typeof t.run==='function';
return Promise.all(tools.filter(ok).map(t=>mc.registerTool({name:t.name,title:t.title,description:t.description,
inputSchema:t.inputSchema||{type:'object',properties:{}},annotations:t.annotations||{},
async execute(input){try{return text(await t.run(input||{}))}catch(e){return{...text('Error: '+(e&&e.message||e)),isError:true}}}},{signal:ac.signal}).then(()=>true,()=>false)))
.then(r=>r.length>0&&r.every(Boolean))};
