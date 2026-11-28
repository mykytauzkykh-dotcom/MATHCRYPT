
const path=require('path');const load=require(path.resolve('verification/harness'));
const R=load(['core.js','adv.js','m6.js'],{quiet:true,dir:process.argv[2]}),M=load(['core.js','adv.js','m6.js'],{quiet:true,dir:process.argv[3]});
const which=process.argv[4];let n=0,d=[];
if(which==='B008'){for(let k=3n;k<4000000n;k+=2n){n++;if(R.strongLucas(k)!==M.strongLucas(k)){d.push(String(k));if(d.length>3)break}}}
else{const lim=3000000,sv=new Uint8Array(lim+1),pr=[];for(let i=2;i<=lim;i++)if(!sv[i]){if(i>100000)pr.push(BigInt(i));for(let j=i*i;j<=lim;j+=i)sv[j]=1}
 let s=7;const r=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};
 for(let i=0;i<20000;i++){const p=pr[Math.floor(r()*pr.length)],q=pr[Math.floor(r()*pr.length)],N=p*q;n++;
  const a=R.factorBig(N),b=M.factorBig(N);if(JSON.stringify(a.list,(k,x)=>typeof x==='bigint'?String(x):x)!==JSON.stringify(b.list,(k,x)=>typeof x==='bigint'?String(x):x)||a.complete!==b.complete){d.push(String(N));if(d.length>3)break}}}
console.log(JSON.stringify({which,n,d}));