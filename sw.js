'use strict';
const CACHE="dyshu-dyshu-diary-af61d071efd6",ASSETS=["./app-qr.svg","./index.html","./app.css","./app.js","./entry-options.js","./storage.js","./install.js","./manifest.webmanifest","./qr.html","./qr.png","./author-qr.png","./assets/author.webp","./family-ui.css","./family-about.js","./family-data.js","./update-check.js","./family-header.css","./family-header.js","./family-author.css","./family-controls.css","./family-calendar.css","./family-calendar.js","./family-patients.css","./family-patients.js","./assets/family-192.png","./assets/family-512.png","./assets/family-maskable-512.png","./assets/family-180.png"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS.map(url=>new Request(url,{cache:'reload'})))));});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('dyshu-dyshu-diary-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('message',e=>{if(e.data==='activate')self.skipWaiting();});
self.addEventListener('fetch',e=>{
 const url=new URL(e.request.url);if(e.request.method!=='GET'||url.origin!==self.location.origin)return;
 const scope=new URL(self.registration.scope);if(!url.pathname.startsWith(scope.pathname))return;
 const name=url.pathname.slice(scope.pathname.length)||'index.html';if(!ASSETS.includes('./'+name))return;
 e.respondWith(caches.open(CACHE).then(async cache=>{const saved=await cache.match('./'+name);return saved||fetch(e.request);}));
});
