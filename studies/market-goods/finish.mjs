import {deflateSync,crc32} from 'node:zlib';
const u=x=>{const b=Buffer.alloc(4);b.writeUInt32BE(x>>>0);return b};
function chunk(name,bytes){
 const data=Buffer.concat([Buffer.from(name),bytes]);
 return Buffer.concat([u(bytes.length),data,u(crc32(data))]);
}
const sat=x=>Math.max(0,Math.min(1,x));
const mix=(a,b,k)=>a.map((x,i)=>x+sat(k)*(b[i]-x));
const fract=x=>x-Math.floor(x);
function noise(x,y,z) {
 let n=Math.imul(x,73856093)^Math.imul(y,19349663)^Math.imul(z,83492791);
 n=Math.imul(n^(n>>>16),0x7feb352d);
 n=Math.imul(n^(n>>>15),0x846ca68b);
 return ((n^(n>>>16))>>>0)/4294967295;
}
function field(x,y,z,s){
 x/=s;y/=s;z/=s;
 const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z);
 const f=x-i,g=y-j,h=z-k;
 const slice=m=>(1-f)*((1-g)*noise(i,j,m)+g*noise(i,j+1,m))+f*((1-g)*noise(i+1,j,m)+g*noise(i+1,j+1,m));
 return (1-h)*slice(k)+h*slice(k+1);
}
const paper=[238,211,163],ochre=[210,133,45],brown=[91,39,15],cream=[255,241,201],ink=[28,39,31];
const bread=['sourdough','croissant','baguette'];
function finish(name,mat,base,x,y,z) {
 const fine=field(x,y,z,1.5), grain=field(x,y,z,4.5), cloud=field(x,y,z,19);
 let c=base,l=1+.048*(fine-.5)+.054*(grain-.5);
 if(bread.includes(name)){
   const w=name==='sourdough'?120:80;
   const crust=(.37*grain+.58*cloud+.32*fine-.55)*1.56;
   const raised=mat==='painted_smooth.1';
   c=raised?mix([230,168,83],cream,.3+fine*.85):mix([129,53,13],[237,157,56],.3+crust+.08*z/w);
   if(name==='croissant'){
     const curl=fract(Math.abs(x)*.19+Math.sin((y-z)*.087)*.67+grain*.24);
     l*=.88+.24*curl;
     if(mat==='painted_smooth.16')l*=1.12;
   }else if(z>w*.44){
     const flour=sat((fine*.62+cloud*.44+grain*.31-.745)*3);
     c=mix(c,cream,.7*flour);
   }
   l*=.8+.36*fine+.09*cloud;
   if(fine<.17)l*=.51;
 }else if(name==='fish' && (mat==='metal_sheet.16'||mat==='metal_sheet.12')){
   const row=Math.floor((y+120)/7);
   const a=fract(x/8+row*.5),b=fract((y+120)/7);
   const scale=Math.abs(Math.hypot((a-.5)*1.8,b*.84)-.79);
   const dark=mat==='metal_sheet.12';
   c=mix([237,226,198],[36,80,95],dark?.92:(y+52)/108+.15*(cloud-.5));
   if(x> -135&&x<142) {
     l*=scale<.09?.76:scale<.19?1.18:.95+.12*grain;
     if(Math.abs(y-6+Math.cos(x*.018)*7)<2)l*=1.27;
     if(dark && Math.sin(x*.21+Math.cos(y*.1))>.39)l*=.68;
   }
   if(Math.abs(x+121-y*y*.008)<3) c=[101,69,65];
   if(x< -170 && Math.abs(y+16+(x+180)*.26)<2)c=brown;
 }else if(name==='oyster'){
   const ridge=Math.sin(Math.hypot(x-63,y*1.14)*1.18+cloud*4);
   if(mat==='metal_sheet.17')c=mix([66,65,53],paper,.22+ridge*.18+.47*grain);
   if(mat==='painted_smooth.3')c=mix([119,91,70],[237,207,149],.27+grain*.4+cloud*.27+ridge*.12);
   l*=.87+.21*grain+.15*fine;
 }else if(name==='salami'){
   if(mat==='painted_smooth.15'||mat==='painted_smooth.7'){
     c=mix([116,24,13],[209,86,55],grain*.72+cloud*.25);
     c=mix(c,paper,sat((fine*.64+grain*.36-.65)*7)*(x>124?.94:.57));
     l*=.84+fine*.35;
   }
 }else if(name==='mushrooms'){
   if(mat==='painted_smooth.12') c=mix([61,29,12],[197,137,81],cloud*.65+grain*.29+fine*.12);
   l*=.9+.19*field(x,y,z*.18,1.7);
 }else if(name==='latte'&&z>74){
   if(mat==='painted_smooth.12')c=mix([110,57,26],[221,156,76],sat((Math.hypot(x,y)-32)/17)+grain*.27);
   if(Math.abs(x)<2&&Math.abs(y)<31)c=cream;
   l*=.95+.12*fine;
 }else if(name==='chocolate'&&mat==='painted_smooth.12'){
   c=mix([62,26,15],[123,63,39],grain*.25+cloud*.24);
   if(z>23&&Math.abs((Math.abs(x)+18)%36-18)<7&&Math.abs((y-29)%38-19)<7)l*=.8;
 }else{
   if(mat.startsWith('metal'))l*=.91+.14*fine+.035*Math.sin(z*2);
   const tea=name==='tea-caddy', bar=name==='chocolate';
   if(mat==='painted_smooth.1'&&(bar||y<0)){
     const a=bar?x:tea?x:Math.atan2(x,-y)*40;
     const b=bar?y+43:tea?z-75:z-92;
     if(Math.abs(b)>24&&Math.abs(b)<33&&Math.abs(a)<21&&Math.abs(b)%4<1.6)c=ink;
     if(Math.abs(b)<27&&Math.abs(a)>23&&Math.abs(a)<26)c=ochre;
     l*=.96+.08*fine;
   }
   if(mat==='metal_sheet.18'&&y<0&&z>80&&z<103){
     if(Math.abs(x)<1.2||((x-3*Math.sin(z*.55))**2+((z%9)-4)**2)<9)c=ink;
   }
   if(mat==='painted_smooth.15'&&bar&&Math.abs(y+43)<17&&Math.abs(x)<20&&z>30){
     if(Math.cos(8*Math.atan2(y+43,x))>.68)c=ochre;
   }
 }
 return c.map(a=>Math.round(255*sat(a*l/255)));
}
export function atlas(name,count){
 const tiles=Math.ceil(Math.sqrt(count)), side=1024, size=Math.floor(side/tiles);
 const pixels=Buffer.alloc((side*3+1)*side);let id=0;
 function triangle(mat,colour,tri){
   const base=colour.slice(1).match(/../g).map(x=>parseInt(x,16));
   const x0=id%tiles*size,y0=Math.floor(id/tiles)*size;id++;
   const [a,b,c]=tri.map(p=>[1000*p[0],-1000*p[2],1000*p[1]]);
   const uv=[[3,3],[size-3,3],[3,size-3]];
   for(let y=0;y<size;y++)for(let x=0;x<size;x++){
     if(x+y>size+5)continue;
     const u=sat((x+.5-3)/(size-6)),v=sat((y+.5-3)/(size-6));
     const q=Math.max(1,u+v),k=1-(u+v)/q;
     const p=a.map((v0,j)=>v0*k+(u*b[j]+v*c[j])/q);
     const rgb=finish(name,mat,base,...p);
     const o=(y0+y)*(1+side*3)+1+(x0+x)*3;
     pixels[o]=rgb[0];pixels[o+1]=rgb[1];pixels[o+2]=rgb[2];
   }
   return uv.map(([x,y])=>[(x+x0)/side,(y+y0)/side]);
 }
 function png(){
   if(id!==count)throw Error('Missing atlas faces');
   return Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),
     chunk('IHDR',Buffer.concat([u(side),u(side),Buffer.from([8,2,0,0,0])])),
     chunk('IDAT',deflateSync(pixels)),chunk('IEND',Buffer.alloc(0))]);
 }
 return {triangle,png};
}
