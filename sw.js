// Bible Péniel (ex-Bible du Dr Arkad) — service worker (hors connexion)
const SHELL='bda-shell-v104', DATA='bda-data-v7';
const SHELL_FILES=['./','index.html','manifest.json','fonts/tinos-400i-ext.woff2','fonts/tinos-400i.woff2','fonts/tinos-700i-ext.woff2','fonts/tinos-700i.woff2','fonts/tinos-400-ext.woff2','fonts/tinos-400.woff2','fonts/tinos-700-ext.woff2','fonts/tinos-700.woff2','data/books.json','data/pericopes.json','data/titres.json','data/themes.json','data/resumes/GEN.json','data/resumes/EXO.json','data/resumes/LEV.json','data/resumes/NUM.json','data/resumes/DEU.json','data/resumes/JOS.json','data/resumes/JDG.json','data/resumes/RUT.json','data/resumes/1SA.json','data/resumes/2SA.json','data/resumes/1KI.json','data/resumes/2KI.json','data/resumes/1CH.json','data/resumes/2CH.json','data/resumes/EZR.json','data/resumes/NEH.json','data/resumes/EST.json','data/resumes/JOB.json','data/resumes/PSA.json','data/resumes/PRO.json','data/resumes/ECC.json','data/resumes/SNG.json', 'data/resumes/ISA.json', 'data/resumes/JER.json', 'data/resumes/LAM.json', 'data/resumes/EZK.json', 'data/resumes/DAN.json', 'data/resumes/HOS.json', 'data/resumes/JOL.json', 'data/resumes/AMO.json', 'data/resumes/OBA.json', 'data/resumes/JON.json', 'data/resumes/MIC.json', 'data/resumes/NAM.json', 'data/resumes/HAB.json', 'data/resumes/ZEP.json', 'data/resumes/HAG.json', 'data/resumes/ZEC.json', 'data/resumes/MAL.json','data/resumes/MAT.json','data/resumes/MRK.json','data/resumes/LUK.json','data/resumes/JHN.json','data/resumes/ACT.json','data/resumes/ROM.json','data/resumes/1CO.json','data/resumes/2CO.json','data/resumes/GAL.json','data/resumes/EPH.json','data/resumes/PHP.json','data/resumes/COL.json','data/resumes/1TH.json','data/resumes/2TH.json','data/resumes/1TI.json','data/resumes/2TI.json','data/resumes/TIT.json','data/resumes/PHM.json','data/resumes/HEB.json','data/resumes/JAS.json','data/resumes/1PE.json','data/resumes/2PE.json','data/resumes/1JN.json','data/resumes/2JN.json','data/resumes/3JN.json','data/resumes/JUD.json','data/resumes/REV.json','icons/icon-192.png','icons/icon-512.png','icons/favicon-64.png','icons/apple-180.png','icons/mark-192.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(SHELL).then(c=>c.addAll(SHELL_FILES.map(f=>new Request(f,{cache:'no-cache'})))).then(()=>self.skipWaiting()))});
// le lexique et les commentaires déjà téléchargés passent dans la nouvelle mémoire, pour ne pas avoir à les reprendre
async function garder(){
  if(!await caches.has('bda-data-v6'))return;
  const a=await caches.open('bda-data-v6'),n=await caches.open(DATA);
  for(const q of await a.keys())if(/\/data\/(lex|strong|conc|etudes|neuchatel)\//.test(q.url)&&!await n.match(q)){const r=await a.match(q);if(r)await n.put(q,r)}
}
self.addEventListener('activate',e=>{e.waitUntil(garder().catch(()=>{}).then(()=>caches.keys()).then(ks=>Promise.all(ks.filter(k=>![SHELL,DATA,'bda-fonts'].includes(k)).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const req=e.request; if(req.method!=='GET')return;
  const url=new URL(req.url);
  // données bibliques : cache d'abord
  if(url.pathname.includes('/data/all-'))return;
  if(url.pathname.includes('/data/')&&!url.pathname.endsWith('books.json')&&!url.pathname.endsWith('pericopes.json')&&!url.pathname.endsWith('titres.json')&&!url.pathname.endsWith('themes.json')&&!url.pathname.includes('/data/resumes/')){
    e.respondWith(caches.open(DATA).then(c=>c.match(req)).then(r=>r||fetch(req).then(res=>{if(res.ok){const cp=res.clone();caches.open(DATA).then(c=>c.put(req,cp))}return res})));return;
  }
  // police Tinos (livrée avec l'application) : cache d'abord
  if(url.origin===location.origin&&url.pathname.includes('/fonts/')){
    e.respondWith(caches.match(req).then(r=>r||fetch(req)));return;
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
