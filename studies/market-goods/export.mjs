import {atlas} from './finish.mjs';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {join,resolve} from 'node:path';
const [places,harness,output]=process.argv.slice(2);
if (!places||!harness||!output) throw Error("Expected the places checkout, harness checkout and output directory");
const {marketGoods}=await import(pathToFileURL(join(resolve(places),'world/generators/market-goods.mjs')));

const swatches=new Map(JSON.parse(readFileSync(join(harness,'pipeline/kit/palette.json'))).swatches.map(m=>[m.id,m]));
const norm=p=>p.map(a=>a/Math.hypot(...p)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const diff=(a,b)=>a.map((v,i)=>v-b[i]);
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a];
const u32=x=>{const b=Buffer.alloc(4);b.writeUInt32LE(x);return b};
const folder=resolve(output);mkdirSync(folder,{recursive:true});
const manifest=[];
for(const [name,shells] of Object.entries(marketGoods)){
 const art=atlas(name,shells.reduce((s,v)=>s+v.triangles.length,0));
 const chunks=[],primitives=[],materials=[],bufferViews=[],accessors=[];
 let offset=0;
 function attribute(list,position){
  const values=new Float32Array(list.flat()), bytes=Buffer.from(values.buffer);
  const bufferView=bufferViews.push({buffer:0,byteOffset:offset,byteLength:bytes.length,target:34962})-1;
  chunks.push(bytes);offset+=bytes.length;
  const bound=f=>[0,1,2].map(i=>f(...list.map((_,j)=>values[j*3+i])));
  return accessors.push({bufferView,componentType:5126,count:list.length,type:list[0].length===2?'VEC2':'VEC3',...position&&{min:bound(Math.min),max:bound(Math.max)}})-1;
 }
 for(const swatch of new Set(shells.map(s=>s.swatch))){
  const {colour,roughness,metallic}=swatches.get(swatch);
  const material=materials.push({name:swatch,pbrMetallicRoughness:{baseColorTexture:{index:0},metallicFactor:metallic,roughnessFactor:roughness}})-1;
  const pos=[],ns=[];
  for(const {vertices,triangles} of shells.filter(s=>s.swatch===swatch)){
   const v=vertices.map(([x,y,z])=>[x,z,-y]);
   const adjacent=v.map(()=>[]);
   const faces=triangles.map(([a,b,c])=>norm(cross(diff(v[b],v[a]),diff(v[c],v[a]))));
   triangles.forEach((face,i)=>face.forEach(k=>adjacent[k].push(faces[i])));
   triangles.forEach((face,i)=>face.forEach(k=>{
    const near=adjacent[k].filter(n=>dot(n,faces[i])>.64);
    const n=norm([0,1,2].map(j=>near.reduce((s,p)=>s+p[j],0)));
    pos.push(v[k]);ns.push(n);
   }));
  }
  const uvs=[];
  for(let i=0;i<pos.length;i+=3)uvs.push(...art.triangle(swatch,colour,pos.slice(i,i+3)));
  primitives.push({attributes:{POSITION:attribute(pos,true),NORMAL:attribute(ns,false),TEXCOORD_0:attribute(uvs,false)},material});
 }
 const png=art.png(), padding=Buffer.alloc((4-png.length%4)%4);
 const imageView=bufferViews.push({buffer:0,byteOffset:offset,byteLength:png.length})-1;
 chunks.push(png,padding);offset+=png.length+padding.length;
 const json={images:[{bufferView:imageView,mimeType:'image/png'}],textures:[{source:0,sampler:0}],samplers:[{magFilter:9729,minFilter:9729,wrapS:33071,wrapT:33071}],asset:{version:'2.0',generator:'WorldKit · market goods'},scene:0,scenes:[{nodes:[0]}],nodes:[{mesh:0,name}],meshes:[{name,primitives}],materials,accessors,bufferViews,buffers:[{byteLength:offset}]};
 let data=Buffer.from(JSON.stringify(json));data=Buffer.concat([data,Buffer.alloc((4-data.length%4)%4,32)]);
 const glb=Buffer.concat([Buffer.from('glTF'),u32(2),u32(28+data.length+offset),u32(data.length),Buffer.from('JSON'),data,u32(offset),Buffer.from('BIN\0'),...chunks]);
 writeFileSync(folder+'/'+name+'.glb',glb);
 const axes=[0,2,1].map(i=>Math.round(1000*(Math.max(...accessors.filter(a=>a.max).map(a=>a.max[i]))-Math.min(...accessors.filter(a=>a.min).map(a=>a.min[i])))));
 manifest.push({name,file:name+'.glb',size_mm:axes,triangles:shells.reduce((n,s)=>n+s.triangles.length,0)});
}
writeFileSync(folder+'/catalog.json',JSON.stringify({dimensions:'width, depth, height in millimetres',up:'+Y',front:'+Z',products:manifest},null,2));
console.log(manifest.map(i=>i.name+' '+i.size_mm.join('x')).join(' · '));
