/* ===== MATHCRYPT 7.0 — Research Lab 2.0 (verification, complexity, SAC/BIC, AI-code verification, comparison, reproducibility) =====
   Every result is labelled: LIVE (computed now in this browser), RECORDED (embedded from results/*.csv with SHA-256),
   THEORY (value from a cited theorem). Nothing recorded is presented as live, and vice versa. */
(()=>{'use strict';
const M5=window.M5;const{q,T,esc,html}=M5;
const D=()=>M5.LAB2DATA||null;
const tag=k=>'<span class="l2tag l2'+k+'">'+({live:T('НАЖИВО','LIVE'),rec:T('ЗАПИСАНО','RECORDED'),th:T('ТЕОРІЯ','THEORY')})[k]+'</span>';
const tbl=(head,rows)=>M5.table(head,rows.map(r=>r.map(String)));
const recTable=(blk,cap)=>blk?('<p class="mut">'+tag('rec')+' '+esc(blk.file)+' · SHA-256 '+esc(blk.sha256.slice(0,16))+'… '+(cap?'· '+esc(cap):'')+'</p>'+tbl(blk.rows[0],blk.rows.slice(1))):'<p class="mut">'+T('Немає записаних даних у цій збірці.','No recorded data in this build.')+'</p>';
const LAST={};
const exp=(id,name)=>{const r=LAST[id];if(!r){M5.toast(T('Спочатку запустіть експеримент.','Run the experiment first.'));return}
 return{csv:()=>M5.dl(name+'.csv',M5.csv(r.rows),'text/csv;charset=utf-8'),json:()=>M5.dl(name+'.json',JSON.stringify({program:'MATHCRYPT '+M5.ver,experiment:id,label:'LIVE',params:r.params,date:new Date().toISOString(),rows:r.rows},null,1),'application/json')}};
/* ---------- statistics helpers ---------- */
const pTwo=z=>M5.S&&M5.S.erfc?M5.S.erfc(Math.abs(z)/Math.SQRT2):NaN;
function holmCount(ps,a){const s=ps.slice().sort((x,y)=>x-y),m=s.length;let k=0;for(let i=0;i<m;i++){if(s[i]<=a/(m-i))k++;else break}return k}
/* ---------- functions under test (32 → 32 bits) ---------- */
const FUN={mulberry:s=>Math.round(M5.rng(s>>>0)()*4294967296)>>>0,/* the shipped M5.rng: first output as a function of the seed */
 knuth:x=>Math.imul(x>>>0,2654435761)>>>0};
const pop=v=>{v=v-((v>>>1)&0x55555555);v=(v&0x33333333)+((v>>>2)&0x33333333);return(((v+(v>>>4))&0x0F0F0F0F)*0x01010101)>>>24};
function avalanche(fn,N,seed){const f=FUN[fn],r=M5.rng(seed),xs=new Uint32Array(N),D=Array.from({length:32},()=>new Uint32Array(N));
 for(let t=0;t<N;t++){const x=(r()*4294967296)>>>0;xs[t]=x;const y=f(x);for(let i=0;i<32;i++)D[i][t]=(y^f((x^(1<<i))>>>0))>>>0}return D}
/* ---------- sections ---------- */
const SEC=[
['ver','Математична верифікація','Mathematical Verification'],['cx2','Складність алгоритмів','Algorithm Complexity'],
['cs','Криптографічна статистика','Cryptographic Statistics'],['sac','Аналіз SAC','SAC Analysis'],['bic','Аналіз BIC','BIC Analysis'],
['aiv','Верифікація коду, створеного з ІІ','AI Code Verification'],['pc','Порівняння платформ','Platform Comparison'],['rc','Центр відтворюваності','Reproducibility Center']];
const card=(id,aim,model,params,method,limits,body)=>'<details class="l2" id="l2-'+id+'"'+(id==='ver'?' open':'')+'><summary>'+esc(T(...SEC.find(s=>s[0]===id).slice(1)))+'</summary>'+
 '<dl class="l2dl"><dt>'+T('Наукова мета','Scientific aim')+'</dt><dd>'+aim+'</dd><dt>'+T('Математична модель','Mathematical model')+'</dt><dd>'+model+'</dd><dt>'+T('Вхідні параметри','Input parameters')+'</dt><dd>'+params+'</dd><dt>'+T('Методологія','Methodology')+'</dt><dd>'+method+'</dd></dl>'+
 body+'<p class="l2lim"><b>'+T('Обмеження','Limitations')+':</b> '+limits+'</p></details>';
function render(){const d=D();
 const h='<h2>'+esc(T('Дослідницька лабораторія 2.0 (MATHCRYPT 7.0)','Research Lab 2.0 (MATHCRYPT 7.0)'))+'</h2>'+
 '<p class="lead">'+T('Кожен результат позначено: ','Every result is labelled: ')+tag('live')+' '+T('обчислено зараз у цьому браузері; ','computed now in this browser; ')+tag('rec')+' '+T('збережено з файлів results/ (з контрольною сумою SHA-256); ','embedded from results/ files (with SHA-256); ')+tag('th')+' '+T('значення з цитованої теореми.','value from a cited theorem.')+'</p>'+
 card('ver',T('Перевірити, що тест простоти відповідає доведеній межі для свого набору основ.','Check that the primality test matches the proven bound for its base set.'),
  'ψ₁₂ = 318 665 857 834 031 151 167 461, ψ₁₃ = 3 317 044 064 679 887 385 961 981 '+tag('th')+' (Sorenson, Webster, Math. Comp. 86 (2017))',
  '<label>n <input class="w" id="l2n" value="318665857834031151167461" inputmode="numeric"></label>',T('Міллер — Рабін з основами 2…41; для n ≥ ψ₁₃ — додатково сильний тест Люка; результат «ймовірно» не є доведенням.','Miller–Rabin with bases 2…41; for n ≥ ψ₁₃ an extra strong Lucas test; a “probable” result is not a proof.'),
  T('Вище ψ₁₃ сертифікат простоти (ECPP, APR-CL) не будується.','No primality certificate (ECPP, APR-CL) is produced above ψ₁₃.'),
  '<div class="row"><button class="b m" id="l2vgo">'+T('Перевірити n','Test n')+'</button><button class="b" id="l2vtab">'+T('Таблиця контрольних чисел','Table of control numbers')+'</button><button class="b" id="l2vcsv">CSV</button><button class="b" id="l2vjson">JSON</button></div><div id="l2vout"></div>'+
  '<h3>'+T('Незалежна диференційна перевірка (20 властивостей)','Independent differential verification (20 properties)')+'</h3>'+recTable(d&&d.differential,'v7.0')+'<details><summary>'+T('Той самий набір на коді v6.0.0','The same suite on the v6.0.0 code')+'</summary>'+recTable(d&&d.differential_v6,'v6.0.0')+'</details>')+
 card('cx2',T('Розділити кількість операцій, бітову складність і час.','Separate operation counts, bit complexity and time.'),
  T('Евклід: середнє ≈ (12 ln2 / π²)·ln N ≈ 0,584·n кроків для n-бітних входів; швидке піднесення: n піднесень до квадрата + ≈ n/2 множень ','Euclid: average ≈ (12 ln2 / π²)·ln N ≈ 0.584·n steps for n-bit inputs; fast exponentiation: n squarings + ≈ n/2 multiplications ')+tag('th'),
  '<label>'+T('біти','bits')+' <input class="s" id="l2bits" value="64,128,256,512,1024"></label><label>'+T('входів на розмір','inputs per size')+' <input class="s" id="l2k" value="40"></label><label>seed <input class="s" id="l2seed" value="20261128"></label>',
  T('Кількість операцій рахує окрема інструментована копія; її результат порівнюється з функцією програми для кожного входу. Час тут не вимірюється — його вимірює benchmarks/complexity.js.','Operations are counted by a separate instrumented copy whose result is compared with the program’s function on every input. Time is not measured here — benchmarks/complexity.js does that.'),
  T('Нахил емпіричного графіка не доводить асимптотичну оцінку.','An empirical slope does not prove an asymptotic bound.'),
  '<div class="row"><button class="b m" id="l2cgo">'+T('Порахувати операції','Count operations')+'</button><button class="b" id="l2ccsv">CSV</button><button class="b" id="l2cjson">JSON</button></div><div id="l2cout"></div>'+
  '<h3>'+T('Записані вимірювання часу (Node/V8)','Recorded timing measurements (Node/V8)')+'</h3>'+(d?'<p class="mut">'+esc(d.complexity.run_date)+' · Node '+esc(d.complexity.env.node)+' · V8 '+esc(d.complexity.env.v8)+' · '+esc(d.complexity.env.cpu)+'</p>':'')+recTable(d&&d.complexity.summary)+recTable(d&&d.complexity.fits,T('нахили log–log, 128–2048 біт','log–log slopes, 128–2048 bits')))+
 card('cs',T('Відрізнити середній лавинний ефект від SAC і BIC.','Distinguish the average avalanche effect from SAC and BIC.'),
  'A(i, j, x) = F_j(x) ⊕ F_j(x ⊕ e_i);  '+T('середній ефект','average effect')+' = mean A;  SAC: p(i, j) = mean_x A;  BIC: φ(A(i, j, ·), A(i, k, ·))',
  T('див. SAC і BIC нижче','see SAC and BIC below'),T('Записані результати для трьох функцій і трьох розмірів вибірки, поправки Холма та Бенджаміні — Хохберга.','Recorded results for three functions and three sample sizes, Holm and Benjamini–Hochberg corrections.'),
  T('Проходження SAC/BIC не доводить криптографічну стійкість. До RSA і класичних шифрів критерії не застосовуються.','Passing SAC/BIC does not prove cryptographic security. The criteria are not applied to RSA or classical ciphers.'),
  recTable(d&&d.sac,'SAC')+recTable(d&&d.bic,'BIC'))+
 card('sac',T('Оцінити матрицю p(i, j) для генератора MATHCRYPT і контрольної функції.','Estimate the matrix p(i, j) for MATHCRYPT’s generator and a control function.'),
  T('H₀: p(i, j) = ½ для кожної пари; z = (K − N/2)/√(N/4); поправка Холма для 1024 комірок','H₀: p(i, j) = ½ for every pair; z = (K − N/2)/√(N/4); Holm correction over 1024 cells'),
  '<label>'+T('функція','function')+' <select id="l2sf"><option value="mulberry">mulberry32 (M5.rng)</option><option value="knuth">x·2654435761 mod 2³² ('+T('контроль','control')+')</option></select></label><label>N <input class="s" id="l2sn" value="10000"></label><label>seed <input class="s" id="l2ss" value="20261128"></label>',
  T('Випадкові 32-бітні входи з mulberry32(seed); для кожного входу інвертується кожен із 32 біт.','Random 32-bit inputs from mulberry32(seed); every one of the 32 input bits is flipped for each input.'),
  T('Нормальне наближення біноміального розподілу; кількість відхилень без поправки очікувано ≈ 5 % від 1024.','Normal approximation to the binomial; ≈ 5 % of 1024 raw rejections are expected by chance.'),
  '<div class="row"><button class="b m" id="l2sgo">'+T('Обчислити SAC','Compute SAC')+'</button><button class="b" id="l2scsv">CSV</button><button class="b" id="l2sjson">JSON</button><button class="b" id="l2spng">PNG</button></div><div id="l2sout"></div>')+
 card('bic',T('Перевірити незалежність змін різних вихідних бітів.','Test whether changes of different output bits are independent.'),
  'φ = (N·n₁₁ − n₁·n₂)/√(n₁(N − n₁)·n₂(N − n₂));  z = φ√N;  '+T('Холм для 32·496 пар','Holm over 32·496 pairs'),
  '<label>'+T('функція','function')+' <select id="l2bf"><option value="mulberry">mulberry32 (M5.rng)</option><option value="knuth">x·2654435761 mod 2³² ('+T('контроль','control')+')</option></select></label><label>N <input class="s" id="l2bn" value="3000"></label><label>seed <input class="s" id="l2bs" value="20261128"></label>',
  T('Для кожного вхідного біта i — кореляція φ між A(i, j, ·) і A(i, k, ·) для всіх j < k.','For each input bit i — the φ correlation between A(i, j, ·) and A(i, k, ·) for all j < k.'),
  T('Сталі стовпці (p = 0 або 1) дають невизначене φ і пропускаються. Попарна незалежність не означає повної незалежності.','Constant columns (p = 0 or 1) give undefined φ and are skipped. Pairwise independence is not full independence.'),
  '<div class="row"><button class="b m" id="l2bgo">'+T('Обчислити BIC','Compute BIC')+'</button><button class="b" id="l2bcsv">CSV</button><button class="b" id="l2bjson">JSON</button></div><div id="l2bout"></div>')+
 card('aiv',T('Порівняти стратегії перевірки на реальних дефектах v6.0 і контрольованих мутантах.','Compare verification strategies on real v6.0 defects and controlled mutants.'),
  T('мутаційний бал = виявлені / нееквівалентні мутанти; хибнопозитивні — спрацювання на незміненому коді','mutation score = detected / non-equivalent mutants; false positives = detections on the unmodified code'),
  T('7 стратегій, 4 реальні дефекти, 41 ручний і 60 автоматичних мутантів (seed 20261128)','7 strategies, 4 real defects, 41 hand-written and 60 automatic mutants (seed 20261128)'),
  T('verification/mutation_study.py; мутанти існують лише в тимчасових копіях коду.','verification/mutation_study.py; mutants exist only in temporary copies of the code.'),
  T('Один проєкт; ручні мутанти написав той самий асистент, що допомагав писати код; штучні помилки не репрезентують усі помилки ІІ.','One project; hand mutants were written by the same assistant that helped write the code; artificial faults do not represent all AI errors.'),
  recTable(d&&d.verification)+recTable(d&&d.verification_by_class))+
 card('pc',T('Об’єктивно порівняти з SageMath, PARI/GP, CrypTool і SymPy.','Compare objectively with SageMath, PARI/GP, CrypTool and SymPy.'),'—',
  T('однакові входи, фіксовані версії','identical inputs, fixed versions'),T('Функціональне порівняння — за документацією; продуктивність — лише там, де систему справді запущено.','Functionality from documentation; performance only where the system was actually run.'),
  T('SageMath, PARI/GP і SymPy у цьому середовищі не запускались, тому чисел продуктивності для них немає.','SageMath, PARI/GP and SymPy were not run in this environment, so there are no performance numbers for them.'),
  recTable(d&&d.comparison,'MATHCRYPT vs CPython'))+
 card('rc',T('Дати незалежному досліднику все потрібне для повторення.','Give an independent researcher everything needed to repeat the work.'),'—',
  'seed = 20261128',T('Команди, версії й контрольні суми — у REPRODUCIBILITY.md; кожен записаний блок вище має SHA-256 свого файлу.','Commands, versions and checksums are in REPRODUCIBILITY.md; every recorded block above carries the SHA-256 of its file.'),
  T('Час виконання залежить від машини; кількість операцій — ні.','Run times depend on the machine; operation counts do not.'),
  '<pre class="l2pre">python3 verification/differential.py\npython3 verification/mutation_study.py --auto 60\nnode benchmarks/complexity.js &amp;&amp; python3 scripts/analyze_complexity.py\npython3 experiments/sac_bic.py\npython3 scripts/export_lab_data.py &amp;&amp; python3 source/build.py</pre>'+
  '<p>'+T('Версія програми: ','Program version: ')+esc(M5.ver)+' · MR '+T('основи','bases')+': '+esc((M5.MR_BASES||[]).join(', '))+' · ψ₁₃ = '+esc(String(M5.PSI13||''))+'</p>');
 return h}
/* ---------- live experiments ---------- */
const CTRL=[['ψ₁ = 2047',2047n,false],['561 ('+T('Кармайкл','Carmichael')+')',561n,false],['ψ₄',3215031751n,false],['ψ₉ = ψ₁₀ = ψ₁₁',3825123056546413051n,false],['ψ₁₂',318665857834031151167461n,false],['ψ₁₃',3317044064679887385961981n,false],['2⁶¹ − 1',(1n<<61n)-1n,true],['2⁸⁹ − 1',(1n<<89n)-1n,true],['2¹²⁷ − 1',(1n<<127n)-1n,true],['5459 ('+T('сильне псевдопросте Люка','strong Lucas pseudoprime')+')',5459n,false]];
function verRow(name,n,known){const t0=performance.now(),r=M5.primality(n),ms=performance.now()-t0;return[name,String(n),r.prime?T('просте','prime'):T('складене','composite'),r.certainty==='deterministic'?T('детерміновано','deterministic'):T('ймовірно (не доведення)','probable (not a proof)'),r.method,known===undefined?'—':(known?T('просте','prime'):T('складене','composite')),known===undefined?'—':(r.prime===known?'✓':'✗'),ms.toFixed(2)]}
const VH=()=>['', 'n',T('висновок','verdict'),T('певність','certainty'),T('метод','method'),T('відомо (теорія)','known (theory)'),T('збіг','match'),'ms'];
function verGo(all){try{let rows;if(all)rows=CTRL.map(([a,b,c])=>verRow(a,b,c));else{const v=q('#l2n').value.trim();if(!/^\d+$/.test(v))throw Error(T('Введіть натуральне число.','Enter a natural number.'));rows=[verRow('n',BigInt(v))]}
 LAST.ver={params:{mode:all?'control-table':'single'},rows:[VH(),...rows]};html('l2vout','<p>'+tag('live')+'</p>'+tbl(VH(),rows))}catch(e){html('l2vout','<div class="warn">'+esc(e.message)+'</div>')}}
function cxGo(){try{const bits=q('#l2bits').value.split(/[,\s;]+/).filter(Boolean).map(Number),K=Number(q('#l2k').value),seed=Number(q('#l2seed').value)>>>0;
 if(!bits.length||bits.some(b=>!(b>=8&&b<=4096))||!(K>=1&&K<=500))throw Error(T('Біти: 8…4096; входів: 1…500.','Bits: 8…4096; inputs: 1…500.'));
 const r=M5.rng(seed),rb=b=>{let x=1n,i=1;while(i<b){const k=Math.min(24,b-i);x=(x<<BigInt(k))|BigInt(Math.floor(r()*(1<<k)));i+=k}return x};
 const rows=[];for(const b of bits){let se=0,sm=0,okAll=true;for(let t=0;t<K;t++){let a=rb(b),c=rb(b);const g=M5.gcd(a,c);let s=0;while(c){[a,c]=[c,a%c];s++}if(a!==g)okAll=false;se+=s;
   let base=rb(b),e=rb(b),m=rb(b)|1n,res=1n,mul=0;const ref=M5.modpow(base,e,m);base%=m;while(e>0n){if(e&1n){res=res*base%m;mul++}base=base*base%m;mul++;e>>=1n}if(res!==ref)okAll=false;sm+=mul}
  rows.push([b,(se/K).toFixed(2),(se/K/b).toFixed(4),'0.5842',(sm/K).toFixed(1),(sm/K/b).toFixed(4),'1.5',okAll?'✓':'✗'])}
 const head=[T('біти','bits'),T('Евклід: кроки','Euclid: steps'),T('кроки/біт','steps/bit'),T('теорія/біт','theory/bit'),T('піднесення: множення','modpow: multiplications'),T('множення/біт','mult./bit'),T('теорія/біт','theory/bit'),T('збіг із функцією програми','matches program function')];
 LAST.cx2={params:{bits,K,seed},rows:[head,...rows]};html('l2cout','<p>'+tag('live')+' '+T('кількість операцій; теоретичні сталі — ','operation counts; theoretical constants — ')+tag('th')+'</p>'+tbl(head,rows))}catch(e){html('l2cout','<div class="warn">'+esc(e.message)+'</div>')}}
function heat(P){const s=11;let o='<svg xmlns="http://www.w3.org/2000/svg" class="ch" viewBox="0 0 '+(32*s+120)+' '+(32*s+40)+'" width="100%" font-family="Segoe UI,Arial,sans-serif" style="background:#0a0a0c;max-width:'+(32*s+120)+'px;height:auto" role="img" aria-label="SAC heatmap">';
 const col=p=>{const t=Math.max(-1,Math.min(1,(p-.5)*2)),a=[233,233,233],lo=[27,100,190],hi=[231,102,36],e=t<0?lo:hi,u=Math.abs(t);return'rgb('+a.map((v,i)=>Math.round(v+(e[i]-v)*u)).join(',')+')'};
 for(let i=0;i<32;i++)for(let j=0;j<32;j++)o+='<rect x="'+(30+j*s)+'" y="'+(10+i*s)+'" width="'+(s-1)+'" height="'+(s-1)+'" fill="'+col(P[i][j])+'"><title>i='+i+', j='+j+', p='+P[i][j].toFixed(4)+'</title></rect>';
 o+='<text x="'+(30+16*s)+'" y="'+(32*s+30)+'" fill="#ddd" font-size="11" text-anchor="middle">'+esc(T('вихідний біт j','output bit j'))+'</text><text x="12" y="'+(10+16*s)+'" fill="#ddd" font-size="11" text-anchor="middle" transform="rotate(-90 12 '+(10+16*s)+')">'+esc(T('вхідний біт i','input bit i'))+'</text>';
 [[0,'p = 0'],[.5,'p = ½'],[1,'p = 1']].forEach(([p,l],k)=>{o+='<rect x="'+(40+32*s)+'" y="'+(20+k*22)+'" width="14" height="14" fill="'+col(p)+'"/><text x="'+(60+32*s)+'" y="'+(31+k*22)+'" fill="#ddd" font-size="11">'+l+'</text>'});return o+'</svg>'}
function sacGo(){try{const fn=q('#l2sf').value,N=Number(q('#l2sn').value),seed=Number(q('#l2ss').value)>>>0;if(!(N>=100&&N<=100000))throw Error('N: 100…100000');
 const A=avalanche(fn,N,seed),P=[],ps=[],rows=[['i','j','p','count','z','p_value']];let maxd=0,sumd=0,av=0;
 for(let i=0;i<32;i++){P.push([]);const cnt=new Uint32Array(32);for(let t=0;t<N;t++){const d=A[i][t];av+=pop(d);for(let j=0;j<32;j++)cnt[j]+=(d>>>j)&1}
  for(let j=0;j<32;j++){const p=cnt[j]/N,z=(cnt[j]-N/2)/Math.sqrt(N/4),pv=pTwo(z);P[i].push(p);ps.push(pv);maxd=Math.max(maxd,Math.abs(p-.5));sumd+=Math.abs(p-.5);rows.push([i,j,p.toFixed(6),cnt[j],z.toFixed(3),pv.toExponential(3)])}}
 const raw=ps.filter(p=>p<.05).length,ho=holmCount(ps,.05),svg=heat(P);LAST.sac={params:{fn,N,seed},rows,svg};
 html('l2sout','<p>'+tag('live')+'</p><div class="kpis"><div class="kpi"><b>'+(av/N/32/32).toFixed(4)+'</b>'+T('середній лавинний ефект','average avalanche')+'</div><div class="kpi"><b>'+(sumd/1024).toFixed(4)+'</b>'+T('середнє |p − ½|','mean |p − ½|')+'</div><div class="kpi"><b>'+maxd.toFixed(4)+'</b>'+T('макс. |p − ½|','max |p − ½|')+'</div><div class="kpi"><b>'+raw+' / 1024</b>'+T('відхилень без поправки (очік. ≈ 51)','raw rejections (expected ≈ 51)')+'</div><div class="kpi"><b>'+ho+'</b>'+T('відхилень після Холма','rejections after Holm')+'</div></div><div class="wide">'+svg+'</div>')}catch(e){html('l2sout','<div class="warn">'+esc(e.message)+'</div>')}}
function bicGo(){try{const fn=q('#l2bf').value,N=Number(q('#l2bn').value),seed=Number(q('#l2bs').value)>>>0;if(!(N>=100&&N<=20000))throw Error('N: 100…20000');
 const A=avalanche(fn,N,seed),res=[];let skipped=0;
 for(let i=0;i<32;i++){const col=A[i],n1=new Float64Array(32);for(let t=0;t<N;t++){const d=col[t];for(let j=0;j<32;j++)n1[j]+=(d>>>j)&1}
  for(let j=0;j<32;j++)for(let k=j+1;k<32;k++){const vj=n1[j]*(N-n1[j]),vk=n1[k]*(N-n1[k]);if(!vj||!vk){skipped++;continue}
   let n11=0;const mk=(1<<j|1<<k)>>>0;for(let t=0;t<N;t++)if(((col[t]&mk)>>>0)===mk)n11++;const ph=(N*n11-n1[j]*n1[k])/Math.sqrt(vj*vk),z=ph*Math.sqrt(N);res.push([i,j,k,ph,z,pTwo(z)])}}
 const ps=res.map(r=>r[5]),ho=holmCount(ps,.05),raw=ps.filter(p=>p<.05).length;res.sort((a,b)=>Math.abs(b[3])-Math.abs(a[3]));
 const head=['i','j','k','k − j','φ','z','p'],top=res.slice(0,15).map(r=>[r[0],r[1],r[2],r[2]-r[1],r[3].toFixed(4),r[4].toFixed(2),r[5].toExponential(2)]);
 LAST.bic={params:{fn,N,seed},rows:[['i','j','k','phi','z','p_value'],...res.map(r=>[r[0],r[1],r[2],r[3].toFixed(6),r[4].toFixed(3),r[5].toExponential(3)])]};
 html('l2bout','<p>'+tag('live')+'</p><div class="kpis"><div class="kpi"><b>'+res.length+'</b>'+T('пар','pairs')+'</div><div class="kpi"><b>'+raw+'</b>'+T('відхилень без поправки (очік. ≈ 5 %)','raw rejections (expected ≈ 5 %)')+'</div><div class="kpi"><b>'+ho+'</b>'+T('після Холма','after Holm')+'</div><div class="kpi"><b>'+skipped+'</b>'+T('пар зі сталим стовпцем','pairs with a constant column')+'</div></div><p class="mut">'+T('15 пар з найбільшим |φ|:','15 pairs with the largest |φ|:')+'</p>'+tbl(head,top)+
  (fn==='mulberry'?'<p class="mut">'+T('Для mulberry32 корельовані пари мають k − j = 14: останній крок генератора — t ^ (t >>> 14). Це не вразливість безпеки (генератор використовується лише для відтворюваних експериментів), а властивість якості перемішування.','For mulberry32 the correlated pairs have k − j = 14: the generator’s last step is t ^ (t >>> 14). This is not a security vulnerability (the generator only seeds reproducible experiments) but a property of its mixing quality.')+'</p>':''))}catch(e){html('l2bout','<div class="warn">'+esc(e.message)+'</div>')}}
/* ---------- tab ---------- */
M5.addTab('lab2','Дослідницька лабораторія 2.0','Research Lab 2.0','<div id="l2root"></div>',()=>{
 const draw=()=>{q('#l2root').innerHTML=render();
  q('#l2vgo').onclick=()=>verGo(false);q('#l2vtab').onclick=()=>verGo(true);q('#l2cgo').onclick=cxGo;q('#l2sgo').onclick=sacGo;q('#l2bgo').onclick=bicGo;
  [['l2v','ver','mathcrypt_verification'],['l2c','cx2','mathcrypt_opcounts'],['l2s','sac','mathcrypt_sac'],['l2b','bic','mathcrypt_bic']].forEach(([p,id,n])=>{q('#'+p+'csv').onclick=()=>{const e=exp(id,n);e&&e.csv()};q('#'+p+'json').onclick=()=>{const e=exp(id,n);e&&e.json()}});
  q('#l2spng').onclick=()=>LAST.sac&&M5.svgToPng(LAST.sac.svg,'mathcrypt_sac_heatmap.png')};
 draw();document.addEventListener('mc5:lang',draw)});
M5.lab2={avalanche,holmCount,FUN};
/* ---------- regression tests for this module ---------- */
const tt=M5.tt;if(tt){
 tt('v7 Лабораторія 2.0: SAC для контрольної функції x·2654435761 — p(31, 0) = 0 (структурна вада виявляється)',()=>{const A=avalanche('knuth',200,1);let c=0;for(let t=0;t<200;t++)c+=A[31][t]&1;return[String(c),'0']});
 tt('v7 Лабораторія 2.0: поправка Холма відхиляє 3 з p = [0.001, 0.01, 0.02, 0.5] при α = 0.05 (пороги α/4, α/3, α/2, α)',()=>[String(holmCount([.001,.01,.02,.5],.05)),'3']);
}
})();
