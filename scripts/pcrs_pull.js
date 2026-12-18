const {chromium}=require('playwright');const fs=require('fs');
const NAME=process.argv[2], URLN=process.argv[3];
(async()=>{const b=await chromium.launch();const p=await b.newPage();let req;
p.on('request',r=>{if(r.url().includes('executeQuery')&&!req)req={h:r.headers(),b:r.postData()}});
await p.goto('https://www.sspcrs.ie/dv/?pageid=visualAnalyzer&reportmode=full&reportpath=%2F%40Catalog%2Fshared%2FPublications%2FDashboards%2F'+URLN,{timeout:60000,waitUntil:'networkidle'});
await p.waitForTimeout(3000);
const out={};
for (const sch of ['GMS','DPS','LTI']){
 for(let y=2016;y<=2026;y++)for(let m=1;m<=12;m++){
  const ym=`${y}${String(m).padStart(2,'0')}`;
  const body=req.b.split('202411').join(ym).split('>GMS<').join(`>${sch}<`);
  try{const r=await p.evaluate(async([b,h])=>{const x=await fetch('/dv/ui/api/v2/data/executeQuery',{method:'POST',headers:{'content-type':'application/json; charset=UTF-8','x-csrf-token':h['x-csrf-token'],'x-requested-with':'XMLHttpRequest','x-bitech-clientbin':h['x-bitech-clientbin']},body:b});return [x.status,await x.text()]},[body,req.h]);
   out[`${sch}_${ym}`]=r[1];}catch(e){out[`${sch}_${ym}`]='ERR'}
 }
 console.log(sch,'done');
}
fs.writeFileSync(`/tmp/pw/raw_${NAME}.json`,JSON.stringify(out));await b.close()})();
