// Bible du Dr Arkad — service worker (hors connexion)
const SHELL='bda-shell-v56', DATA='bda-data-v6';
const SHELL_FILES=['./','index.html','manifest.json','data/books.json','data/pericopes.json','data/resumes/GEN.json','data/resumes/EXO.json','data/resumes/LEV.json','data/resumes/NUM.json','data/resumes/DEU.json','data/resumes/JOS.json','data/resumes/JDG.json','data/resumes/RUT.json','data/resumes/1SA.json','data/resumes/2SA.json','data/resumes/1KI.json','data/resumes/2KI.json','data/resumes/1CH.json','data/resumes/2CH.json','data/resumes/EZR.json','data/resumes/NEH.json','data/resumes/EST.json','data/resumes/JOB.json','data/resumes/PSA.json','data/resumes/PRO.json','data/resumes/ECC.json','data/resumes/SNG.json', 'data/resumes/ISA.json', 'data/resumes/JER.json', 'data/resumes/LAM.json', 'data/resumes/EZK.json', 'data/resumes/DAN.json', 'data/resumes/HOS.json', 'data/resumes/JOL.json', 'data/resumes/AMO.json', 'data/resumes/OBA.json', 'data/resumes/JON.json', 'data/resumes/MIC.json', 'data/resumes/NAM.json', 'data/resumes/HAB.json', 'data/resumes/ZEP.json', 'data/resumes/HAG.json', 'data/resumes/ZEC.json', 'data/resumes/MAL.json','data/resumes/MAT.json','data/resumes/MRK.json','data/resumes/LUK.json','data/resumes/JHN.json','data/resumes/ACT.json','data/resumes/ROM.json','data/resumes/1CO.json','data/resumes/2CO.json','data/resumes/GAL.json','data/resumes/EPH.json','data/resumes/PHP.json','data/resumes/COL.json','data/resumes/1TH.json','data/resumes/2TH.json','data/resumes/1TI.json','data/resumes/2TI.json','data/resumes/TIT.json','data/resumes/PHM.json','data/resumes/HEB.json','data/resumes/JAS.json','data/resumes/1PE.json','data/resumes/2PE.json','data/resumes/1JN.json','data/resumes/2JN.json','data/resumes/3JN.json','data/resumes/JUD.json','data/resumes/REV.json','icons/icon-192.png','icons/icon-512.png','icons/favicon-64.png','icons/apple-180.png','icons/mark-192.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(SHELL).then(c=>c.addAll(SHELL_FILES.map(f=>new Request(f,{cache:'no-cache'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>![SHELL,DATA,'bda-fonts'].includes(k)).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const req=e.request; if(req.method!=='GET')return;
  const url=new URL(req.url);
  // données bibliques : cache d'abord
  if(url.pathname.includes('/data/all-'))return;
  if(url.pathname.includes('/data/')&&!url.pathname.endsWith('books.json')&&!url.pathname.endsWith('pericopes.json')&&!url.pathname.includes('/data/resumes/')){
    e.respondWith(caches.open(DATA).then(c=>c.match(req)).then(r=>r||fetch(req).then(res=>{if(res.ok){const cp=res.clone();caches.open(DATA).then(c=>c.put(req,cp))}return res})));return;
  }
  // polices Google : cache d'abord
  if(url.host.includes('fonts.g')){
    e.respondWith(caches.match(req).then(r=>r||fetch(req).then(res=>{const cp=res.clone();caches.open('bda-fonts').then(c=>c.put(req,cp));return res}).catch(()=>new Response('',{status:503}))));return;
  }
  // application : réseau d'abord, sans la mémoire de 10 minutes du navigateur (pour recevoir les mises à jour), sinon cache
  if(url.origin===location.origin){
    e.respondWith(fetch(req,{cache:'no-cache'}).then(res=>{if(res.ok){const cp=res.clone();caches.open(SHELL).then(c=>c.put(req,cp))}return res}).catch(()=>caches.match(req).then(r=>r||caches.match('index.html'))));
  }
});
