// Eight Arms, One Ramen Pot — code-drawn 1024x1024 PNG, Node stdlib only.
import { deflateSync } from "node:zlib";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const W = 1024, H = 1024;
const buf = new Uint8Array(W * H * 3);
type C = [number, number, number];
const hex = (s: string): C => [parseInt(s.slice(1,3),16), parseInt(s.slice(3,5),16), parseInt(s.slice(5,7),16)];
function blend(x:number,y:number,c:C,a:number){
  if(x<0||y<0||x>=W||y>=H||a<=0) return;
  a=Math.min(1,a); const i=(y*W+x)*3;
  buf[i]=buf[i]*(1-a)+c[0]*a; buf[i+1]=buf[i+1]*(1-a)+c[1]*a; buf[i+2]=buf[i+2]*(1-a)+c[2]*a;
}
// shape fill from signed distance function over bbox
function sdf(x0:number,y0:number,x1:number,y1:number,c:C,a:number,f:(x:number,y:number)=>number){
  const X0=Math.max(0,Math.floor(x0)),X1=Math.min(W-1,Math.ceil(x1)),Y0=Math.max(0,Math.floor(y0)),Y1=Math.min(H-1,Math.ceil(y1));
  for(let y=Y0;y<=Y1;y++)for(let x=X0;x<=X1;x++){const d=f(x+0.5,y+0.5); if(d<1) blend(x,y,c,a*Math.min(1,Math.max(0,0.5-d+0.5)));}
}
const circ=(cx:number,cy:number,r:number,c:C,a=1)=>sdf(cx-r-2,cy-r-2,cx+r+2,cy+r+2,c,a,(x,y)=>Math.hypot(x-cx,y-cy)-r);
function ell(cx:number,cy:number,rx:number,ry:number,c:C,a=1,rot=0){
  const R=Math.max(rx,ry),cs=Math.cos(rot),sn=Math.sin(rot);
  sdf(cx-R-2,cy-R-2,cx+R+2,cy+R+2,c,a,(x,y)=>{const dx=x-cx,dy=y-cy,u=(dx*cs+dy*sn)/rx,v=(-dx*sn+dy*cs)/ry;return (Math.hypot(u,v)-1)*Math.min(rx,ry);});
}
function capsule(x1:number,y1:number,x2:number,y2:number,r:number,c:C,a=1){
  sdf(Math.min(x1,x2)-r-2,Math.min(y1,y2)-r-2,Math.max(x1,x2)+r+2,Math.max(y1,y2)+r+2,c,a,(x,y)=>{
    const dx=x2-x1,dy=y2-y1,t=Math.max(0,Math.min(1,((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy||1)));
    return Math.hypot(x-(x1+dx*t),y-(y1+dy*t))-r;});
}
function rrect(x:number,y:number,w:number,h:number,r:number,c:C,a=1){
  sdf(x-2,y-2,x+w+2,y+h+2,c,a,(px,py)=>{const qx=Math.abs(px-(x+w/2))-(w/2-r),qy=Math.abs(py-(y+h/2))-(h/2-r);
    return Math.hypot(Math.max(qx,0),Math.max(qy,0))+Math.min(Math.max(qx,qy),0)-r;});
}
function poly(pts:[number,number][],c:C,a=1){
  const xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]);
  sdf(Math.min(...xs)-2,Math.min(...ys)-2,Math.max(...xs)+2,Math.max(...ys)+2,c,a,(x,y)=>{
    let inside=false,d=1e9;
    for(let i=0,j=pts.length-1;i<pts.length;j=i++){
      const [xi,yi]=pts[i],[xj,yj]=pts[j];
      if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)inside=!inside;
      const dx=xj-xi,dy=yj-yi,t=Math.max(0,Math.min(1,((x-xi)*dx+(y-yi)*dy)/(dx*dx+dy*dy||1)));
      d=Math.min(d,Math.hypot(x-(xi+dx*t),y-(yi+dy*t)));}
    return inside?-d:d;});
}
// quadratic bezier stroke, width tapering w0->w1; optional outline pass
function arm(p0:[number,number],p1:[number,number],p2:[number,number],w0:number,w1:number,c:C,outline?:C,suckers=true){
  const pass=(col:C,extra:number)=>{let prev=p0;
    for(let i=1;i<=42;i++){const t=i/42,u=1-t;
      const p:[number,number]=[u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0],u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]];
      capsule(prev[0],prev[1],p[0],p[1],(w0+(w1-w0)*t)/2+extra,col);prev=p;}};
  if(outline)pass(outline,5);
  pass(c,0);
  // suckers: pale dots along underside
  if(suckers) for(let i=0;i<7;i++){const t=0.22+i*0.11,u=1-t;
    const x=u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0],y=u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1];
    circ(x,y+(w0+(w1-w0)*t)*0.22,Math.max(4,(w0+(w1-w0)*t)*0.13),hex("#ffd9c4"),0.85);}
}
function steam(cx:number,cy:number,h:number,amp:number,w:number,a:number){
  let prev:[number,number]=[cx,cy];
  for(let i=1;i<=40;i++){const t=i/40;
    const p:[number,number]=[cx+Math.sin(t*9+cx)*amp*t,cy-h*t];
    capsule(prev[0],prev[1],p[0],p[1],w*(1-t*0.45),hex("#fff6e8"),a*(1-t*0.55));prev=p;}
}
const OUT=hex("#4a1f2b"), SKIN=hex("#ff7a66"), SKIN2=hex("#f45d52"), PALE=hex("#ffb199");

// ---------- background: warm wall ----------
for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const t=y/H, glow=Math.max(0,1-Math.hypot(x-512,y-430)/760);
  const i=(y*W+x)*3;
  buf[i]=58+70*glow+18*(1-t); buf[i+1]=34+42*glow+8*(1-t); buf[i+2]=44+26*glow;
}
// wall planks + back shelf band
for(let x=64;x<W;x+=128) capsule(x,120,x,760,3,hex("#2e1a24"),0.5);
rrect(0,118,1024,14,4,hex("#5d3423"));
rrect(28,300,250,16,6,hex("#6e4028")); rrect(746,300,250,16,6,hex("#6e4028"));
// jars & bowls on shelves
for(const [x,c] of [[70,"#d94f3d"],[140,"#e9a13b"],[205,"#7fb069"]] as [number,string][]){
  rrect(x,238,52,64,10,hex(c)); rrect(x+4,226,44,16,6,hex("#3a2430")); ell(x+26,262,14,20,hex("#ffffff"),0.22);}
for(const [x,c] of [[780,"#e9a13b"],[850,"#d94f3d"],[915,"#4e9a8f"]] as [number,string][]){
  rrect(x,238,52,64,10,hex(c)); rrect(x+4,226,44,16,6,hex("#3a2430")); ell(x+26,262,14,20,hex("#ffffff"),0.22);}
// noren curtain strips top
for(let i=0;i<5;i++){const x=212+i*122; rrect(x,0,112,128,4,i%2?hex("#274156"):hex("#2f5068"));
  circ(x+56,62,26,hex("#f3e5c8"),0.9); circ(x+56,62,17,i%2?hex("#274156"):hex("#2f5068"));}
// hanging lanterns
function lantern(cx:number,cy:number,r:number,c:string){
  for(let i=4;i>0;i--)circ(cx,cy,r+i*26,hex("#ffb85c"),0.05);
  capsule(cx,0,cx,cy-r,3,hex("#2b1a20"));
  ell(cx,cy,r,r*0.82,hex(c)); ell(cx,cy,r*0.62,r*0.82,hex("#ffd27a"),0.55);
  for(const k of [-0.66,-0.33,0,0.33,0.66]) ell(cx+k*r,cy,r*0.16,r*0.8,hex("#000000"),0.0);
  capsule(cx-r*0.8,cy-r*0.45,cx+r*0.8,cy-r*0.45,3,hex("#8c2f22"),0.6);
  capsule(cx-r*0.92,cy,cx+r*0.92,cy,3,hex("#8c2f22"),0.6);
  capsule(cx-r*0.8,cy+r*0.45,cx+r*0.8,cy+r*0.45,3,hex("#8c2f22"),0.6);
  rrect(cx-16,cy-r*0.82-12,32,14,4,hex("#3a2430")); rrect(cx-16,cy+r*0.82-2,32,14,4,hex("#3a2430"));
  capsule(cx,cy+r*0.82+12,cx,cy+r*0.82+44,4,hex("#e9a13b"));
}
lantern(112,196,62,"#ff8a3d"); lantern(912,196,62,"#ff8a3d"); lantern(512,86,46,"#e94f3d");

// ---------- arms behind body (drawn first) ----------
// 1 top-left: order ticket high
arm([430,470],[300,330],[196,238],64,34,SKIN,OUT);
// 5 top-right: service bell high
arm([600,470],[730,320],[838,232],64,34,SKIN,OUT);
// 2 left: ladle over big pot
arm([400,560],[250,520],[168,452],68,36,SKIN2,OUT);
// 6 right: frying pan
arm([628,560],[790,540],[884,470],68,36,SKIN2,OUT);

// ---------- octopus body ----------
ell(512,610,205,190,SKIN2); // mantle base behind counter
ell(512,600,205,190,OUT,0); // noop keep order clear
// head dome with outline via larger shape
ell(512,452,196,208,OUT);
ell(512,452,186,198,SKIN);
ell(512,392,150,140,hex("#ff8f73"),0.8);          // top light
ell(430,350,62,86,PALE,0.55,-0.4);                 // highlight
ell(616,520,66,110,SKIN2,0.65,0.3);                // side shade
// spots
for(const [x,y,r] of [[408,318,15],[462,288,11],[586,300,13],[632,360,10],[382,392,9]] as number[][])
  circ(x,y,r,hex("#e84e44"),0.55);
// apron bib
poly([[428,586],[596,586],[640,760],[384,760]],hex("#fdf3df"));
poly([[428,586],[596,586],[604,632],[420,632]],hex("#e94f3d"));
capsule(428,586,384,760,5,OUT,0.35); capsule(596,586,640,760,5,OUT,0.35);
// apron emblem: little ramen bowl + pocket
ell(512,692,52,20,hex("#274156")); ell(512,688,46,16,hex("#f2a541"));
for(let i=0;i<5;i++)ell(482+i*15,686,12,4,hex("#ffe3a1"));
capsule(548,676,584,646,5,hex("#6e4028")); capsule(558,680,592,654,5,hex("#8a5a33"));
rrect(462,726,100,40,8,hex("#f3e5c8")); capsule(462,726,562,726,4,hex("#d9c49a"));
// headband (hachimaki): white band, red disc, tails flying right
poly([[330,372],[694,372],[688,300],[336,300]],hex("#fff8ea"));
poly([[330,372],[694,372],[692,352],[332,352]],hex("#e8d9bd"));
capsule(332,372,692,372,5,OUT,0.45);
circ(512,336,30,hex("#e2362c")); circ(512,336,30,hex("#ffffff"),0.12);
arm([688,330],[768,306],[812,352],26,12,hex("#fff8ea"),OUT,false); // cloth tail 1
arm([688,356],[752,378],[792,430],22,11,hex("#f3e5c8"),OUT,false); // cloth tail 2
circ(512,336,12,hex("#ff8a7a"),0.8);
// focused face: brows angled, eyes looking down-left at pot, determined mouth
capsule(398,452,472,430,13,OUT); capsule(552,430,626,452,13,OUT); // brows
ell(438,492,40,46,hex("#ffffff")); ell(586,492,40,46,hex("#ffffff"));
circ(424,506,21,hex("#2b1a20")); circ(572,506,21,hex("#2b1a20"));
circ(417,498,7,hex("#ffffff")); circ(565,498,7,hex("#ffffff"));
ell(372,552,34,20,hex("#ff9d8a"),0.9); ell(652,552,34,20,hex("#ff9d8a"),0.9); // cheeks
// open determined mouth (small o, tasting focus)
ell(512,566,26,32,OUT); ell(512,574,16,20,hex("#a63a4a")); ell(512,584,12,9,hex("#ff8fa3"));
// sweat drop of effort
poly([[676,452],[700,500],[652,500]],hex("#bfe6ff")); circ(676,500,24,hex("#bfe6ff")); circ(668,492,7,hex("#ffffff"));

// ---------- front arms ----------
// 3 mid-left: chopsticks lifting noodles high (hero action)
arm([398,650],[268,640],[206,560],62,32,SKIN,OUT);
// 7 mid-right: sprinkling scallions over bowl
arm([626,650],[756,640],[818,566],62,32,SKIN,OUT);
// 4 low-left: serving bowl toward viewer
arm([420,720],[300,770],[218,812],60,34,SKIN2,OUT);
// 8 low-right: second bowl / turning knob hand with spoon
arm([604,720],[724,776],[812,816],60,34,SKIN2,OUT);

// ---------- counter ----------
rrect(0,792,1024,232,0,hex("#7a4526"));
rrect(0,792,1024,34,0,hex("#a66a38"));
rrect(0,820,1024,8,0,hex("#5d3423"));
for(let x=86;x<W;x+=172) capsule(x,842,x,1024,4,hex("#5d3423"),0.65);
for(let i=0;i<26;i++){const x=(i*173)%1024; capsule(x,806,x+70,806,3,hex("#c98d52"),0.5);} // wood grain
// red counter cloth strip
rrect(0,884,1024,44,0,hex("#b83a30"),0.92);
for(let x=40;x<W;x+=96) circ(x,906,13,hex("#f3e5c8"),0.85);

// ---------- big ramen pot (left, ladle target) ----------
ell(196,742,128,34,hex("#2b1a20"));                 // stove shadow
rrect(84,646,224,104,18,hex("#8d99ae")); rrect(84,646,224,104,18,hex("#000000"),0);
poly([[84,664],[308,664],[292,750],[100,750]],hex("#aab6c6"));
poly([[84,664],[150,664],[140,750],[100,750]],hex("#d7dee8"),0.8);
ell(196,650,116,36,OUT); ell(196,648,108,31,hex("#f2a541")); // broth
ell(196,646,88,23,hex("#ffc65c"));
for(let i=0;i<9;i++)ell(130+i*17,640+((i*29)%14),16,6,hex("#ffe3a1"),0.9); // noodle swirls in broth
capsule(70,690,88,690,10,OUT); capsule(304,690,322,690,10,OUT); // handles
steam(150,620,150,26,13,0.5); steam(220,616,180,32,15,0.55); steam(196,624,120,20,10,0.45);

// ladle in arm-2 tip (168,452), cup held clear left of the pot, pouring in
capsule(168,452,104,566,10,hex("#6e4028")); capsule(168,452,104,566,5,hex("#a66a38"));
ell(98,584,42,26,OUT); ell(98,580,38,22,hex("#5d6b7d")); ell(98,574,31,16,hex("#f2a541"));
ell(90,570,18,8,hex("#ffc65c"));
capsule(126,600,158,648,6,hex("#ffc65c"),0.95); // pour stream into pot
circ(168,452,18,SKIN2);

// ticket in arm-1 tip
poly([[150,168],[238,150],[250,252],[162,270]],hex("#fff8ea"));
poly([[150,168],[238,150],[242,196],[154,214]],hex("#ffe9b8"));
for(let i=0;i<3;i++)capsule(168,222+i*16,226,212+i*16,5,hex("#8a7a63"),0.8);
circ(196,238,17,SKIN); // fingertip grip over ticket

// bell in arm-5 tip: domed service bell on a saucer base
ell(838,214,58,15,OUT); ell(838,210,54,13,hex("#8d99ae"));
poly([[786,210],[890,210],[866,146],[810,146]],hex("#f6c453"));
ell(838,150,30,16,hex("#f6c453")); ell(820,178,13,28,hex("#ffe9a8"),0.95);
capsule(792,196,884,196,5,hex("#c98a1b"),0.8); circ(838,132,13,hex("#e2362c"));
for(const [x,y] of [[764,140],[912,140],[838,104]] as number[][]){ // ring motion marks
  capsule(x-14,y,x+14,y,6,hex("#ffd27a")); }
circ(838,232,18,SKIN);

// pan in arm-6 tip (884,470) with gyoza flipping
capsule(884,470,806,512,11,OUT);
ell(742,536,92,40,OUT); ell(742,530,86,36,hex("#3c4656")); ell(742,526,72,28,hex("#59677c"));
for(const [x,y] of [[700,516],[742,506],[784,518]] as number[][]){ // gyoza
  ell(x,y,26,15,hex("#f6d9a8")); ell(x,y-6,20,9,hex("#e9a13b"));}
ell(742,452,26,15,hex("#f6d9a8")); ell(742,446,20,9,hex("#e9a13b")); // flipping gyoza
capsule(706,486,690,462,5,hex("#ffd27a")); capsule(778,486,794,462,5,hex("#ffd27a"));
steam(716,500,90,18,9,0.4); steam(772,502,80,16,8,0.35);

// ---------- bowls on counter ----------
function bowl(cx:number,cy:number,s:number,body:string){
  ell(cx,cy+52*s,86*s,16*s,hex("#2b1a20"),0.45);
  poly([[cx-96*s,cy],[cx+96*s,cy],[cx+58*s,cy+62*s],[cx-58*s,cy+62*s]],hex(body));
  poly([[cx-96*s,cy],[cx-40*s,cy],[cx-30*s,cy+62*s],[cx-58*s,cy+62*s]],hex("#ffffff"),0.18);
  rrect(cx-42*s,cy+58*s,84*s,12*s,5*s,OUT);
  ell(cx,cy,96*s,30*s,OUT); ell(cx,cy-2*s,88*s,25*s,hex("#f2a541"));
  ell(cx,cy-3*s,70*s,18*s,hex("#ffc65c"));
  for(let i=0;i<7;i++)ell(cx-52*s+i*17*s,cy-6*s+((i*23)%10)*s,15*s,5*s,hex("#ffe3a1"));
  // egg half + narutomaki + nori + scallions
  ell(cx+38*s,cy-10*s,22*s,14*s,hex("#fff8ea")); circ(cx+38*s,cy-11*s,9*s,hex("#f59e0b"));
  circ(cx-42*s,cy-9*s,15*s,hex("#ffffff")); circ(cx-42*s,cy-9*s,8*s,hex("#ff8fab"));
  poly([[cx+58*s,cy-8*s],[cx+88*s,cy-52*s],[cx+104*s,cy-44*s],[cx+76*s,cy-2*s]],hex("#1f3d33"));
  for(let i=0;i<8;i++)circ(cx-20*s+((i*37)%70)*s,cy-14*s+((i*19)%16)*s,4.5*s,hex("#57a639"));
  steam(cx-26*s,cy-34*s,86*s,16*s,8*s,0.42); steam(cx+24*s,cy-36*s,104*s,20*s,9*s,0.46);
}
bowl(512,806,1.05,"#274156");       // hero bowl centre front
bowl(838,842,0.72,"#b83a30");       // right bowl (sprinkle target)
bowl(196,856,0.66,"#2f6f5e");       // left small bowl

// noodle lift: chopsticks from arm-3 tip (206,560) down to left bowl, noodles hanging
capsule(206,560,150,820,7,hex("#6e4028")); capsule(222,548,196,822,7,hex("#8a5a33"));
for(let i=0;i<7;i++){const x=158+i*9; // hanging noodle strands wavy
  let prev:[number,number]=[x,596];
  for(let j=1;j<=16;j++){const t=j/16;const p:[number,number]=[x+Math.sin(t*10+i)*7,596+196*t];
    capsule(prev[0],prev[1],p[0],p[1],4.2,hex("#ffd97a"));prev=p;}}
ell(186,590,44,17,hex("#ffe3a1")); // noodle bundle at sticks
circ(206,560,17,SKIN); // grip

// scallion sprinkle from arm-7 tip over right bowl
circ(818,566,17,SKIN);
for(let i=0;i<16;i++){const x=786+((i*67)%104)-((i*i*13)%40),y=606+i*11+((i*29)%17);
  circ(x,y,6,hex("#57a639")); circ(x,y,2.6,hex("#cdeeb0"));}

// arm-4 tip drapes a striped towel over the counter front, sparkle-clean
poly([[240,804],[326,818],[316,914],[232,900]],hex("#fdf3df"));
poly([[238,838],[322,852],[320,876],[236,862]],hex("#4e9a8f"));
poly([[236,884],[318,898],[316,914],[232,900]],hex("#e94f3d"));
capsule(240,804,326,818,4,OUT,0.4);
for(const [x,y] of [[216,772],[348,792],[282,940]] as number[][]){
  capsule(x-12,y,x+12,y,5,hex("#ffd27a")); capsule(x,y-12,x,y+12,5,hex("#ffd27a"));}
circ(218,812,18,SKIN2);
// spoon in arm-8 tip over centre-right
capsule(812,816,716,742,8,hex("#8d99ae")); ell(706,734,24,15,hex("#c9d3df"),1,-0.6);
circ(812,816,18,SKIN2);

// flying garnish + motion arcs for busyness
for(const [x,y] of [[330,300],[690,286],[300,470],[724,452]] as number[][])
  circ(x,y,6,hex("#57a639"));
capsule(120,380,180,352,6,hex("#ffd27a"),0.8); capsule(844,352,904,380,6,hex("#ffd27a"),0.8);

// customer silhouettes bottom corners (backs of heads, chopsticks up)
for(const [cx,c] of [[86,"#274156"],[938,"#5b2a3a"]] as [number,string][]){
  circ(cx,1010,86,hex(c)); ell(cx,952,58,40,hex("#f2c09a"));
  circ(cx,928,62,hex("#2b1a20")); // hair
  capsule(cx+(cx<512?66:-66),958,cx+(cx<512?118:-118),884,6,hex("#8a5a33"));
  capsule(cx+(cx<512?78:-78),966,cx+(cx<512?132:-132),898,6,hex("#6e4028"));
}
// warm vignette
for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const d=Math.hypot(x-512,y-500)/760; if(d>0.72){const a=Math.min(0.34,(d-0.72)*0.9);blend(x,y,hex("#1d0f16"),a);}
}

// ---------- PNG encode ----------
const crcTable=new Int32Array(256);
for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xedb88320^(c>>>1):c>>>1;crcTable[n]=c;}
function crc32(b:Uint8Array){let c=0xffffffff;for(let i=0;i<b.length;i++)c=crcTable[(c^b[i])&255]^(c>>>8);return (c^0xffffffff)>>>0;}
function chunk(type:string,data:Uint8Array){
  const out=new Uint8Array(12+data.length),dv=new DataView(out.buffer);
  dv.setUint32(0,data.length); for(let i=0;i<4;i++)out[4+i]=type.charCodeAt(i);
  out.set(data,8); dv.setUint32(8+data.length,crc32(out.subarray(4,8+data.length))); return out;
}
const raw=new Uint8Array(H*(1+W*3));
for(let y=0;y<H;y++){raw[y*(1+W*3)]=0;raw.set(buf.subarray(y*W*3,(y+1)*W*3),y*(1+W*3)+1);}
const ihdr=new Uint8Array(13),dv=new DataView(ihdr.buffer);
dv.setUint32(0,W);dv.setUint32(4,H);ihdr[8]=8;ihdr[9]=2;
const png=Buffer.concat([
  Buffer.from([137,80,78,71,13,10,26,10]),
  Buffer.from(chunk("IHDR",ihdr)),
  Buffer.from(chunk("IDAT",deflateSync(raw,{level:9}))),
  Buffer.from(chunk("IEND",new Uint8Array(0))),
]);
const dir=process.env.MAKEFUN_OUTPUT_DIR||"/output";
mkdirSync(dir,{recursive:true});
writeFileSync(join(dir,"entry.png"),png);
console.log(`wrote ${join(dir,"entry.png")} ${png.length} bytes`);
