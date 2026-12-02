// Scan for Cyrillic text in the English interface, one fresh page per tab (isolated), on open and after clicking up to
// 6 visible computation buttons (downloads/clear/import/benchmarks/run-all excluded). Per-tab timeout 45 s.
// Usage: node i18n_scan.js <html> <out.json> [tab,tab,...]
const pw=require('playwright'),fs=require('fs'),path=require('path');
const CYR=/[А-Яа-яІіЇїЄєҐґ]/;
async function scanTab(b,file,id){
 const c=await b.newContext({viewport:{width:1400,height:900},acceptDownloads:true});
 await c.route('**/*',r=>{const u=r.request().url();return(u.startsWith('file:')||u.startsWith('blob:')||u.startsWith('data:'))?r.continue():r.abort()});
 await c.addInitScript(()=>{try{localStorage.setItem('mc5_lang','en')}catch(e){};window.alert=()=>{};window.confirm=()=>true;window.prompt=()=>null;window.print=()=>{};});
 const p=await c.newPage();p.on('dialog',d=>d.dismiss().catch(()=>{}));
 const grab=()=>p.evaluate(([t,re])=>{const R=new RegExp(re);const s=document.getElementById('t-'+t);if(!s)return[];const out=new Set();
   const w=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const v=n.nodeValue.trim();if(!v||!R.test(v))continue;
   const el=n.parentElement;if(!el||el.closest('script,style,textarea'))continue;const cs=getComputedStyle(el);if(cs.display==='none'||cs.visibility==='hidden'||(!el.offsetParent&&cs.position!=='fixed'))continue;out.add(v.slice(0,160))}
   s.querySelectorAll('input').forEach(i=>{if(R.test(i.placeholder||''))out.add('[placeholder] '+i.placeholder.slice(0,100));if(i.type!=='hidden'&&i.offsetParent&&R.test(i.value||''))out.add('[value] '+i.value.slice(0,100))});
   return[...out]},[id,CYR.source]);
 const work=(async()=>{
  await p.goto('file://'+file);await p.waitForTimeout(900);
  await p.evaluate(t=>M5.openTab(t,true),id);await p.waitForTimeout(300);
  const onOpen=await grab();
  const btns=await p.$$eval('#t-'+id+' button',bs=>bs.map((x,i)=>({i,txt:x.textContent.trim().slice(0,40),vis:!!x.offsetParent})).filter(x=>x.vis&&!/csv|json|export|download|завант|експорт|clear|очист|reset|скин|import|імпорт|backup|резерв|print|друк|pdf|copy|копі|delete|видал|all tests|усі тести|run all|benchmark|бенчмарк|start|старт|ркрит|open/i.test(x.txt)).slice(0,6));
  for(const bt of btns){await Promise.race([p.evaluate(([t,i])=>{const x=document.querySelectorAll('#t-'+t+' button')[i];x&&setTimeout(()=>x.click(),0)},[id,bt.i]),new Promise(r=>setTimeout(r,4000))]);await p.waitForTimeout(500)}
  await p.waitForTimeout(500);
  const after=await grab();
  return{open:onOpen,afterRun:after.filter(x=>!onOpen.includes(x)),buttons:btns.map(x=>x.txt)};})();
 const r=await Promise.race([work,new Promise(r=>setTimeout(()=>r({timeout:true}),45000))]);
 await c.close().catch(()=>{});return r;}
(async()=>{
 const file=path.resolve(process.argv[2]);const b=await pw.chromium.launch({executablePath:'/usr/bin/google-chrome'});
 let ids;{const c=await b.newContext();const p=await c.newPage();await p.goto('file://'+file);await p.waitForTimeout(800);ids=await p.$$eval('#tabs button[data-t]',bs=>bs.map(x=>x.dataset.t));await c.close();}
 if(process.argv[4])ids=process.argv[4].split(',');
 const res={};const Q=[...ids];
 await Promise.all([0,1,2,3].map(async()=>{while(Q.length){const id=Q.shift();res[id]=await scanTab(b,file,id);fs.appendFileSync(process.argv[3]+'.log',id+' '+(res[id].timeout?'TIMEOUT':(res[id].open.length+'/'+res[id].afterRun.length))+'\n')}}));
 const ordered={};ids.forEach(i=>ordered[i]=res[i]);fs.writeFileSync(process.argv[3],JSON.stringify(ordered,null,1));
 console.log('done',ids.length);await b.close();process.exit(0)})();
