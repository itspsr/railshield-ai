const CACHE='railshield-demo-v1';const FILES=['./','./index.html','./style.css','./app.js','./assets/logo.svg','./assets/sample.json','./assets/sample-qr.svg'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k.startsWith('railshield-demo-')).map(k=>caches.delete(k))))));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==self.location.origin||new URL(e.request.url).pathname.includes('/api/'))return;e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)));});
