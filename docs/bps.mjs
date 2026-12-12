/* SPDX-License-Identifier: AGPL-3.0-or-later */
export const BASE_SHA1 = "41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc";
export const SIZE = 16*1024*1024;
const table = Uint32Array.from({length:256}, (_,i)=>{
  for(let j=0;j<8;j++) i=(i>>>1)^((i&1)?0xedb88320:0);
  return i>>>0;
});
export function crc32(bytes) {
  let c=0xffffffff;
  for(const b of bytes) c=(c>>>8)^table[(c^b)&255];
  return (c^0xffffffff)>>>0;
}
export function applyBPS(source, patch) {
  if(patch.length<19 || String.fromCharCode(...patch.subarray(0,4))!=="BPS1") throw Error("Not a BPS patch.");
  const end=patch.length-12, view=new DataView(patch.buffer,patch.byteOffset,patch.byteLength);
  if(crc32(patch.subarray(0,patch.length-4))!==view.getUint32(patch.length-4,true)) throw Error("Patch checksum failed.");
  if(crc32(source)!==view.getUint32(end,true)) throw Error("ROM does not match this patch.");
  let p=4, outPos=0, sourcePos=0, targetPos=0;
  function number(){
    let n=0,shift=1;
    for(let i=0;i<8;i++){
      if(p>=end) throw Error("Truncated patch.");
      const b=patch[p++]; n+=(b&127)*shift;
      if(!Number.isSafeInteger(n)) throw Error("Invalid patch number.");
      if(b&128) return n;
      shift*=128; n+=shift;
    }
    throw Error("Invalid patch number.");
  }
  function signed(){const n=number();return (n%2?-1:1)*Math.floor(n/2);}
  const sourceSize=number(), targetSize=number(), metadata=number();
  if(sourceSize!==source.length || targetSize<1 || targetSize>32*1024*1024 || metadata>end-p) throw Error("Invalid patch size.");
  p+=metadata;
  const target=new Uint8Array(targetSize);
  while(outPos<targetSize){
    const action=number(), length=Math.floor(action/4)+1;
    if(length>targetSize-outPos) throw Error("Patch writes outside target.");
    switch(action%4){
      case 0:
        if(outPos+length>source.length) throw Error("Invalid source read.");
        target.set(source.subarray(outPos,outPos+length),outPos);break;
      case 1:
        if(p+length>end) throw Error("Truncated literal.");
        target.set(patch.subarray(p,p+length),outPos);p+=length;break;
      case 2:
        sourcePos+=signed();
        if(sourcePos<0 || sourcePos+length>source.length) throw Error("Invalid source copy.");
        target.set(source.subarray(sourcePos,sourcePos+length),outPos);sourcePos+=length;break;
      case 3:
        targetPos+=signed();
        if(targetPos<0 || targetPos>=outPos) throw Error("Invalid target copy.");
        for(let i=0;i<length;i++) target[outPos+i]=target[targetPos++];
        break;
    }
    outPos+=length;
  }
  if(p!==end || crc32(target)!==view.getUint32(end+4,true)) throw Error("Output checksum failed.");
  return target;
}
const enc=new TextEncoder(), dec=new TextDecoder();
export function hasMarker(bytes, text){
  const marker=enc.encode(text);
  outer: for(let i=0;i<=bytes.length-marker.length;i++){
    for(let j=0;j<marker.length;j++) if(bytes[i+j]!==marker[j]) continue outer;
    return true;
  } return false;
}
// Append one stored file to a standard non-ZIP64 archive without decompressing
// or changing existing app files or Unix permissions.
export function addGameToZip(zip, game){
  const v=new DataView(zip.buffer,zip.byteOffset,zip.byteLength);
  let e=-1;
  for(let i=zip.length-22;i>=Math.max(0,zip.length-65557);i--){
    if(v.getUint32(i,true)===0x06054b50 && i+22+v.getUint16(i+20,true)===zip.length){e=i;break;}
  }
  if(e<0) throw Error("Invalid app ZIP.");
  const count=v.getUint16(e+10,true), size=v.getUint32(e+12,true), offset=v.getUint32(e+16,true);
  if(v.getUint16(e+4,true)||v.getUint16(e+6,true)||v.getUint16(e+8,true)!==count||count>=65534||offset+size!==e) throw Error("Unsupported app ZIP.");
  let p=offset; const names=new Set();
  for(let i=0;i<count;i++){
    if(p+46>e||v.getUint32(p,true)!==0x02014b50) throw Error("Invalid ZIP directory.");
    const n=v.getUint16(p+28,true),x=v.getUint16(p+30,true),c=v.getUint16(p+32,true);
    if(p+46+n+x+c>e) throw Error("Invalid ZIP entry.");
    const name=dec.decode(zip.subarray(p+46,p+46+n));
    if(!name.startsWith(".dailyred/")||name.includes("..")||name.includes("\\")||names.has(name)) throw Error("Unexpected ZIP path.");
    names.add(name);p+=46+n+x+c;
  }
  if(p!==e||names.has(".dailyred/dailyred")||names.has(".dailyred/dailyred.gba")||!["q2app","run","q2-dailyred","title-menu.rgb565"].every(n=>names.has(".dailyred/"+n))) throw Error("Select a ROM-free Daily Red app ZIP.");
  const name=enc.encode(".dailyred/dailyred"), sum=crc32(game);
  const local=new Uint8Array(30+name.length), central=new Uint8Array(46+name.length), tail=new Uint8Array(22);
  const l=new DataView(local.buffer),c=new DataView(central.buffer),t=new DataView(tail.buffer);
  const u16=(a,p,n)=>a.setUint16(p,n,true),u32=(a,p,n)=>a.setUint32(p,n,true);
  u32(l,0,0x04034b50);u16(l,4,20);u16(l,12,33);u32(l,14,sum);u32(l,18,game.length);u32(l,22,game.length);u16(l,26,name.length);local.set(name,30);
  u32(c,0,0x02014b50);u16(c,4,0x0314);u16(c,6,20);u16(c,14,33);u32(c,16,sum);u32(c,20,game.length);u32(c,24,game.length);u16(c,28,name.length);u32(c,38,0x81a40000);u32(c,42,offset);central.set(name,46);
  u32(t,0,0x06054b50);u16(t,8,count+1);u16(t,10,count+1);u32(t,12,size+central.length);u32(t,16,offset+local.length+game.length);
  return new Blob([zip.subarray(0,offset),local,game,zip.subarray(offset,e),central,tail],{type:"application/zip"});
}
