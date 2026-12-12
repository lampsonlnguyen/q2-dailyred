import {BASE_SHA1,SIZE,applyBPS,hasMarker,addGameToZip} from "./bps.mjs";
const el=id=>document.getElementById(id);
let rom,patch,game,epoch=0;
function update(){el("apply").disabled=!(rom&&patch);el("game").disabled=!game;el("zip").disabled=!game;}
function say(msg){el("status").textContent=msg;}
async function selectROM(file){
  const id=++epoch;rom=game=null;update();say("");
  if(!file)return;
  try{
    if(file.size!==SIZE)throw Error("Expected a 16 MiB FireRed v1.0 ROM.");
    const bytes=new Uint8Array(await file.arrayBuffer());
    const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-1",bytes)),b=>b.toString(16).padStart(2,"0")).join("");
    if(hash!==BASE_SHA1)throw Error("Unsupported ROM. Use an unmodified English FireRed v1.0 dump.");
    if(id!==epoch)return;
    rom=bytes;el("rom-status").textContent="Verified: "+file.name;
  }catch(e){if(id===epoch)el("rom-status").textContent=e.message;}
  update();
}
el("rom").onchange=e=>selectROM(e.target.files[0]);
const drop=el("drop");
drop.ondragover=e=>{e.preventDefault();drop.classList.add("active");};
drop.ondragleave=()=>drop.classList.remove("active");
drop.ondrop=e=>{e.preventDefault();drop.classList.remove("active");selectROM(e.dataTransfer.files[0]);};
let patchEpoch=0;
async function choosePatch(file){
  ++patchEpoch;game=null;patch=null;update();
  if(!file)return;
  try{if(file.size>34*1024*1024)throw Error("Patch too large.");patch=new Uint8Array(await file.arrayBuffer());el("patch-status").textContent="Local patch selected.";}
  catch(e){el("patch-status").textContent=e.message;}update();
}
el("patch").onchange=e=>choosePatch(e.target.files[0]);
async function getFile(path){const res=await fetch(path);if(!res.ok)throw Error("File unavailable.");return new Uint8Array(await res.arrayBuffer());}
(async()=>{const id=patchEpoch;try{const bytes=await getFile("dailyred.bps");if(id!==patchEpoch)return;patch=bytes;el("patch-status").textContent="Published patch ready.";}catch(e){if(id===patchEpoch)el("patch-status").textContent="Published patch is not available yet. Select a locally generated BPS patch.";}update();})();
el("apply").onclick=()=>{game=null;try{const result=applyBPS(rom,patch);if(result.length!==SIZE||!hasMarker(result,"DAILYRED-CONF-V2")||!hasMarker(result,"DAILYRED-STATUS1"))throw Error("Not a compatible Daily Red build.");game=result;say("Patched and verified. Ready to download.");}catch(e){say(e.message);}update();};
function save(blob,name){const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),30000);}
el("game").onclick=()=>save(new Blob([game],{type:"application/octet-stream"}),"dailyred");
el("zip").onclick=async()=>{const data=game;if(!data)return;el("zip").disabled=true;try{const file=el("app").files[0];if(file&&file.size>32*1024*1024)throw Error("App ZIP too large.");const zip=file?new Uint8Array(await file.arrayBuffer()):await getFile("q2-dailyred.zip");save(addGameToZip(zip,data),"q2-dailyred-ready.zip");say("Complete package downloaded.");}catch(e){say(e.message+" Select the ROM-free app ZIP if needed.");}finally{update();}};
