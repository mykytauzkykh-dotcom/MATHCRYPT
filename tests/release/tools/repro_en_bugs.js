// Reproduces English-mode defects of the original (v1) tabs. Usage: node repro_en_bugs.js <html> <out.json>
const pw=require('playwright'),path=require('path'),fs=require('fs');
async function withPage(b,file,fn){const c=await b.newContext();await c.route('**/*',r=>{const u=r.request().url();return u.startsWith('file:')?r.continue():r.abort()});
 await c.addInitScript(()=>{try{localStorage.setItem('mc5_lang','en')}catch(e){}});const p=await c.newPage();await p.goto('file://'+file);await p.waitForTimeout(900);
 try{return await Promise.race([fn(p),new Promise(r=>setTimeout(()=>r({hung:true}),15000))])}finally{await c.close().catch(()=>{})}}
(async()=>{const file=path.resolve(process.argv[2]);const b=await pw.chromium.launch({executablePath:'/usr/bin/google-chrome'});const R={};
 for(const lvl of [0,1,2]) R['gen_level_'+lvl]=await withPage(b,file,async p=>{await p.evaluate(()=>M5.openTab('gen',true));
   await p.evaluate(i=>{document.getElementById('gl').selectedIndex=i},lvl);
   await p.evaluate(()=>setTimeout(()=>document.getElementById('gnew').click(),0));await p.waitForTimeout(800);
   return await Promise.race([p.evaluate(()=>({task:document.getElementById('gp').textContent,opt:document.getElementById('gl').value})),new Promise(r=>setTimeout(()=>r({hung:true}),5000))])});
 for(const i of [0,1,2]) R['theory_'+i]=await withPage(b,file,async p=>{await p.evaluate(()=>M5.openTab('theory',true));
   return p.evaluate(i=>{const s=document.getElementById('ts');s.selectedIndex=i;s.dispatchEvent(new Event('change'));return{option:s.value,text:document.getElementById('tout').textContent.slice(0,80)}},i)});
 R.dioadv_hint=await withPage(b,file,async p=>{await p.evaluate(()=>M5.openTab('dioadv',true));return p.evaluate(()=>[...document.querySelectorAll('#t-dioadv p.mut')].map(e=>e.textContent).filter(t=>/One line|Один рядок/.test(t)))});
 fs.writeFileSync(process.argv[3],JSON.stringify(R,null,1));console.log(JSON.stringify(R,null,1));await b.close();process.exit(0)})();
