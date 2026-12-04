// 내비 페이지 전용 서비스워커: 앱 셸을 캐시해 오프라인에서도 화면이 열리고, 지도 타일은 본 만큼 저장합니다.
// 사이트의 다른 페이지(index.html 등)와 경로 API 요청에는 개입하지 않습니다.
const SHELL = "navi-shell-v1", TILES = "navi-tiles-v1";
const SHELL_FILES = ["/navi.html","/manifest.webmanifest","/icons/navi.svg","/icons/icon-192.png","/icons/icon-512.png",
  "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css","https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"];

self.addEventListener("install", e=>{
  e.waitUntil(caches.open(SHELL).then(c=>Promise.all(SHELL_FILES.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting()));
});
self.addEventListener("activate", e=>{
  e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>![SHELL,TILES].includes(k)).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
});
self.addEventListener("fetch", e=>{
  const req = e.request; if(req.method!=="GET") return;
  const url = new URL(req.url);
  if(url.hostname==="tile.openstreetmap.org"){
    e.respondWith(caches.open(TILES).then(async c=>{
      const hit = await c.match(req); if(hit) return hit;
      try{ const res = await fetch(req); if(res.ok) c.put(req, res.clone()); return res; }catch(err){ return hit || Response.error(); }
    }));
  } else if(SHELL_FILES.some(f=>req.url.endsWith(f) || req.url===f)){
    e.respondWith(fetch(req).then(res=>{ caches.open(SHELL).then(c=>c.put(req,res.clone())); return res; }).catch(()=>caches.match(req)));
  }
});
