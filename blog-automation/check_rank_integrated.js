const {chromium,devices}=require('playwright');const D=process.argv[2];
const Q=["명동 에어컨 청소","명동 시스템에어컨 청소","의왕 에어컨 청소","의왕 시스템에어컨 청소","문정동 에어컨 청소","문정동 사무실 에어컨 청소","송파 사무실 에어컨 청소","송파 에어컨 청소"];
(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',proxy:{server:process.env.HTTPS_PROXY}});
const run=async(kind,qs)=>{const c=await b.newContext(kind=='M'?{...devices['iPhone 13'],deviceScaleFactor:1,locale:'ko-KR'}:{viewport:{width:1400,height:900},locale:'ko-KR'});
for(const q of qs){const p=await c.newPage();const u=(kind=='M'?'https://m.search.naver.com/search.naver?query=':'https://search.naver.com/search.naver?query=')+encodeURIComponent(q);
await p.goto(u,{waitUntil:'domcontentloaded',timeout:20000}).catch(()=>{});await p.waitForTimeout(1200);
const r=await p.evaluate(()=>{const seen=new Set(),o=[];for(const a of document.querySelectorAll('a[href*="blog.naver.com/"],a[href*="cafe.naver.com/"]')){const m=a.href.match(/(blog|cafe)\.naver\.com\/([\w-]+)\/(\d{6,})/);const t=a.innerText.trim().replace(/\s+/g,' ');if(!m||t.length<9||seen.has(m[3]))continue;const y=Math.round(a.getBoundingClientRect().top+scrollY);if(!a.offsetParent)continue;seen.add(m[3]);o.push([y,m[2],t.slice(0,44)])}
o.sort((a,b)=>a[0]-b[0]);const h=[...document.querySelectorAll('h2,h3')].filter(e=>e.offsetParent&&e.innerText.trim()).map(e=>[Math.round(e.getBoundingClientRect().top+scrollY),e.innerText.trim().replace(/\s+/g,' ').slice(0,22)]);
const T=document.body.innerText;return{o,h,H:document.body.scrollHeight,place:['올바른종합환경','아이엠클리닝'].filter(x=>T.includes(x))}});
console.log(`\n## ${kind} ${q} (길이 ${r.H})`,'이름노출:',r.place.join(',')||'-');console.log(' 영역:',r.h.map(x=>x.join(':')).slice(0,12).join(' / '));r.o.slice(0,12).forEach((x,i)=>console.log(['psw2322','pink123bird'].includes(x[1])?' ★':'  ',i+1,...x));
if(q=='명동 에어컨 청소'||q=='문정동 사무실 에어컨 청소')await p.screenshot({path:`${D}/${kind}_${q[0]}.png`,clip:{x:0,y:0,width:kind=='M'?390:1100,height:Math.min(r.H,5000)},fullPage:true}).catch(e=>console.log('shot',e.message.slice(0,80)));await p.close()}};
await Promise.all([run('P',Q.slice(0,4)),run('P',Q.slice(4)),run('M',Q.slice(0,4)),run('M',Q.slice(4))]);await b.close()})()
