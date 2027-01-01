// ---------- shared props ----------
function ferrySide(o={}){ // facing right, origin on the waterline
  const d=o.d||C.DARK;shape([[-150,-34,1],[120,-38,1],[166,-46,1],[140,8,1],[-138,8,1]],d,{seed:4,ink:0,rim:[o.l||C.GOLD,10,[.9,-.5]]});
  fill(box(-128,-66,232,30),o.b||C.OLV,{seed:5,amp:1.5});fill(box(-112,-94,186,28),o.b2||C.SAGE,{seed:6,amp:1.5});fill(corners([[30,-120],[74,-120],[84,-94],[24,-94]]),o.b||C.OLV,{seed:7,amp:1});
  fill(corners([[-84,-132],[-48,-132],[-44,-94],[-90,-94]]),C.HOT,{seed:8,amp:1});fill(box(-86,-134,40,9),C.INK,{seed:8,amp:.6});
  for(let i=0;i<10;i++)fill(box(-118+i*21,-59,11,12),C.AMBER,{seed:20+i,amp:.6});for(let i=0;i<6;i++)fill(box(-100+i*28,-87,16,11),C.CREAM,{seed:40+i,amp:.6});
  fill(box(36,-113,38,9),C.AMBER,{seed:60,amp:.6});ink([[52,-120],[52,-160]],3,{seed:61});ink([[-130,-66],[-130,-84],[-112,-84]],2.5,{seed:62});ink([[104,-38],[104,-58],[128,-58],[130,-40]],2.5,{seed:63})}
function bird(x,y,s,f){at(x,y,s,()=>{const k=f;ink([[-34,-10*k],[-16,-16*k],[0,0],[16,-16*k],[34,-10*k]],6,{seed:3,t0:.1,t1:.1})})}
// ---------- 1 the sea ----------
function S_sea(t,T){cam(960+t*6,540-t*3,1.02+t*.011,()=>{sky('#161c0e','#5d6b30',0,640);const sx=1240,sy=390;
  fill(ell(sx,sy,204,204,0,22),C.SUN,{seed:4,amp:1});
  clouds(t,[[1560,150,1300,150,C.CLOUD,26,3],[620,120,900,110,C.CLOUD,22,8],[1090,470,980,96,C.CLOUD,30,15],[1760,430,760,104,C.CLOUD,24,22],[300,420,620,70,C.CLOUDD,18,31],[1420,300,520,40,C.CLOUD,38,44]],-.27);
  const hz=612;island(260,hz,640,120,11,C.SEA3,{pw:1.3});island(1640,hz,620,150,12,C.SEA3,{sk:1.3});island(960,hz,360,66,13,C.SEA3);island(1180,hz,210,92,16,C.SEA3,{pw:1.6});
  // water
  fill([[-200,hz,1],[2200,hz,1],[2200,1400,1],[-200,1400,1]],C.SEA2,{seed:20,amp:1});fill([[-200,760,1],[500,742],[1100,764],[2200,746,1],[2200,1400,1],[-200,1400,1]],C.SEA,{seed:21,amp:8});
  for(let i=0;i<34;i++){const u=i/34,y=hz+10+Math.pow(u,1.5)*440;dash(h1(i*3+5)*2100-60+vn(t*.5+i,i)*24,y,90+u*220,2+u*6,u<.35?C.SEA3:C.SEA2)}
  glitter(sx,hz+6,1100,u=>150+u*210,C.GOLD,{t:t*1.6,seed:41,g0:9,g1:34,w0:4,w1:17,n:3});glitter(sx,hz+4,1080,u=>70+u*100,C.CREAM,{t:t*1.9,seed:42,g0:10,g1:36,w0:4,w1:13,n:2,gapAt:.2});
  island(560,hz+22,620,206,14,C.MOSS,{lit:C.GOLD,lw:20,sk:.86,tex:C.NIGHT,dir:[.9,-.35]});island(1830,hz+30,700,250,15,C.NIGHT,{lit:C.SAGE,lw:14,dir:[-.95,-.3],tex:C.DARK,sk:1.15});
  // village lights
  for(let i=0;i<9;i++)dash(1620+i*26+h1(i)*10,hz+18-h1(i+4)*12,7,7,C.AMBER);
  const fx=850+t*52;dry([[fx-420,hz+74],[fx-240,hz+72],[fx-90,hz+70]],10,C.CREAM,{seed:25,d:.5});const fy=hz+70+Math.sin(t*2)*2.5;
  for(let i=0;i<9;i++){const u=((t*.42+i/9)%1);fill(ell(fx-66-u*190+vn(i,3)*8,fy-140-u*34-vn(i+t,4)*8,7+u*24,6+u*13,0,8),u<.5?C.OLV:C.SAGE,{seed:30+i,amp:2})}
  for(let i=0;i<4;i++){const q=(t-3.12-i*.1);if(q>0&&q<1.5)fill(ell(fx-58+q*30*(i-1),fy-150-q*70-i*12,(10+q*30)*(1-q/1.7),(9+q*24)*(1-q/1.7),0,8),C.CREAM,{seed:50+i,amp:2.4})}
  at(fx,fy,.98,()=>{ferrySide();ink([[36+Math.cos(t*5)*16,-126],[36-Math.cos(t*5)*16,-126]],4,{seed:70})},Math.sin(t*1.6)*.008);
  at(520,hz+96+Math.sin(t*2.3)*4,1,()=>{fill([[-54,-12,1],[40,-14,1],[58,-20,1],[46,6],[-44,6]],C.DARK,{seed:71,amp:1});fill(box(-26,-34,26,22),C.OLV,{seed:72,amp:.8});ink([[16,-14],[16,-62]],3,{seed:73});fill(ell(16,-64,6+Math.sin(t*11)*1.5,6,0,7),C.AMBER,{seed:74,amp:.6});dash(0,18,90,6,C.GOLD);dash(8,30,50,5,C.GOLD)},Math.sin(t*2.3+1)*.05);
  if(t%1.4<.45)at(1826,hz-196,1,()=>{fill(ell(0,0,15,15,0,8),C.CREAM,{seed:75,amp:1});{const g=ctx.createLinearGradient(0,0,-520,0);g.addColorStop(0,'rgba(245,236,210,.5)');g.addColorStop(1,'rgba(245,236,210,0)');fill([[0,-4,1],[-520,-58,1],[-520,50,1],[0,4,1]],g,{seed:76})}});fill(box(1819,hz-206,14,40),C.CREAM,{seed:77,amp:.8});
  for(let i=0;i<5;i++)dash(fx-70+i*40+vn(t*3+i,9)*8,hz+86+i%2*9,70,5,C.DARK);
  });
  // near pine, slower parallax
  cam(960+t*16,540,1.03+t*.02,()=>{const sw=Math.sin(t*1.7)*5;limb([[-160,-10],[120,46],[360,26],[560,74]],40,10,C.INK,{seed:60,ink:0});[[60,52,420,96],[350,44,360,86],[590,100,270,64]].forEach((p,i)=>pad(p[0],p[1],p[2],p[3],300+i,{col:'#10150a',lit:C.OLV,mid:C.MOSS,nl:26,sway:sw}));
    // the harbour wall
    ctx.save();ctx.translate(78,0);fill([[-400,866,1],[-240,866,1],[-240,1200,1],[-400,1200,1]],'#1a2012',{seed:65,amp:1});
    fill([[-260,866,1],[330,878,1],[432,918,1],[-260,918,1]],'#6d7645',{seed:66,amp:1});fill([[-260,918,1],[432,918,1],[432,1200,1],[-260,1200,1]],'#2c3520',{seed:67,amp:1});fill([[-260,918,1],[60,918,1],[-90,1200,1],[-260,1200,1]],'#1a2012',{seed:68,amp:1});fill([[250,918,1],[432,918,1],[432,1080,1],[340,1080,1]],'#39442a',{seed:69,amp:1});fill([[-260,1040,1],[432,1030,1],[432,1042,1],[-260,1053,1]],'#141a0d',{seed:70,amp:1});
    ink([[-260,917],[432,917]],6,{seed:71,col:C.RIM,t0:1,t1:.8});ink([[432,918],[432,1200]],4,{seed:72,col:C.RIM,t0:1,t1:1});fill([[60,896,1],[300,890,1],[240,914,1],[20,916,1]],'rgba(17,19,10,.55)',{seed:73,amp:1});
    for(let i=0;i<5;i++){const q=(t*.55+i*.21)%1;ink(arc(560-i*34+q*10,1092-i*26,60+q*26,15+q*8,3.5,6.1,7),5*(1-q)+1,{seed:80+i,col:C.CREAM,t0:.1,t1:.1})}
    // the cat follows the gull, then the ferry; the horn lifts its ears
    const look=lerp(.05,.5,io((t-.3)/1.5)),perk=pulse(t,3.16,.9);at(268,910,1.02,()=>catSit({t,ta:1,hy:-perk*8,hr:-.10*pulse(t,.3,2.2)-perk*.06,head:{yaw:look,gx:lerp(.1,.7,io((t-.2)/1.5)),gy:-.3*pulse(t,.2,2),pupil:lerp(.35,.6,io((t-.5)/.5))+perk*.3,blink:pulse(t,1.95,.3)*1.3+pulse(t,3.75,.3)*1.3,earL:pulses(t,[.9,2.6],.24)*-.8+perk*.35,earR:pulses(t,[1.5],.24)*.8-perk*.3,wind:.18}}));ctx.restore()});
  const g=Math.sin(t*5);bird(1480+t*26,250-t*9,1,.6+.5*g);bird(1572+t*24,300-t*7,.7,.6+.5*Math.sin(t*5+1.6));
  const u=t/2.7;if(u<1)gull(lerp(540,2060,u),350-Math.sin(u*3)*120,1.5,t,-.12)}
function catBackTurn(x,y,s,t,o){at(x,y,s,()=>catBack({...o,t}))}
// gull in side view, facing right
function gull(x,y,s,t,r=0,o={}){const f=Math.sin(t*(o.f||9)),d=o.d||C.CREAM;at(x,y,s,()=>{const wing=(k,c,sd)=>fill([[-16,-4],[12,-6],[4+k*4,-30*f-10],[-14,-66*f-6,1],[-26,-30*f]],c,{seed:sd,amp:.7,step:4});wing(1,C.SAGE,1);
  fill([[-50,2,1],[-28,-8],[8,-11],[30,-9],[44,-2],[28,6],[0,10],[-30,7]],d,{seed:2,amp:.6,step:4});fill([[40,-5,1],[56,0,1],[40,2,1]],C.GOLD,{seed:3,amp:.3,step:3});fill(ell(33,-4,2.4,2.6,0,6),C.INK,{seed:4,amp:.1,step:2});wing(0,d,5);fill([[-14,-66*f-6,1],[-8,-50*f-6],[-20,-48*f-4]],C.INK,{seed:6,amp:.5,step:4})},r)}
function olive(x,y,r,rot){at(x,y,1,()=>{const Q=fill(ell(0,0,r*1.18,r,0,14),C.HOT,{seed:1,amp:.8,step:4});clip(Q,()=>{fill(ell(-r*.3,r*.42,r*1.15,r*.95,0,12),C.HOTD,{seed:2,amp:.8});fill(ell(r*.42,-r*.42,r*.26,r*.17,.5,8),C.CREAM,{seed:3,amp:.4,step:3})});outline(Q,Math.max(2.4,r*.14),{seed:4});ink([[r*1.1,0],[r*1.45,-r*.16]],Math.max(2,r*.14),{seed:5,col:C.RUST})},rot)}
// a brushed bar of light crossing the picture, u 0..1
// ---------- 3 from above ----------
let SURF=0;
const ISL=(()=>{const r=rng(5),A=[];const fixed=[[330,210,330,230],[1540,860,360,250],[1660,210,240,170],[700,-70,120,86]];const keep=[[1180,1120],[260,560],[1400,-60],[2300,620],[-300,80]];fixed.forEach(f=>A.push(f));let g=0;while(A.length<120&&g++<9000){const x=960+(r()-.5)*5400,y=540+(r()-.5)*3300,s=(A.length<40?60:34)+r()*r()*(A.length<40?290:120);if(keep.some(k=>Math.hypot(k[0]-x,k[1]-y)<s+190))continue;const u=clamp(((x-760)*.72-(y-800)*-.69)/1,-9e9,9e9);
  // keep the ferry lane (a line going up-right) clear
  const d=Math.abs((x-820)*.62+(y-700)*.785);if(d<s*1.15+(x<820?300+(820-x)*.1:120))continue;if(A.some(a=>Math.hypot(a[0]-x,(a[1]-y)*1.2)<a[2]+s+46))continue;A.push([x,y,s,s*(.6+.3*r())])}return A})();
function isleTop(x,y,rx,ry,i){const n=10,P=Array.from({length:n},(_,k)=>{const a=k/n*TAU,q=1+.26*vn(k*1.7,i*3+1);return[x+Math.cos(a)*rx*q,y+Math.sin(a)*ry*q]}),sc=(f,dx,dy)=>P.map(p=>[x+dx+(p[0]-x)*f,y+dy+(p[1]-y)*f]);
  fill(sc(1.13,10,14),C.INK,{seed:i,amp:3});{const k=1.1+.035*Math.sin(SURF*2.6+i);fill(sc(k,0,0),C.SEA3,{seed:i+1,amp:5});if(rx>60)fill(sc(k-.035,0,0),C.SEA2,{seed:i+1,amp:5})}fill(sc(1.05+.012*Math.sin(SURF*2.6+i+1),0,0),C.CREAM,{seed:i+8,amp:3});fill(sc(1.03,0,0),C.AMBER,{seed:i+2,amp:3});
  const Q=fill(sc(.97,0,0),C.OLV,{seed:i+3,amp:3});clip(Q,()=>{fill(sc(.95,rx*.24,ry*.26),C.MOSS,{seed:i+4,amp:4});if(rx>90)for(let k=0;k<4;k++){const q=smooth(sc(.78-k*.18,rx*(-.06-.03*k),ry*(-.08-.02*k)),true);outline(rough(q,2,i+k),3,{seed:i+20+k,col:k%2?C.DARK:C.SAGE})}
    const r=rng(i*13+3),m=Math.round(rx*ry/1500);for(let k=0;k<m;k++){const a=r()*TAU,d=Math.sqrt(r())*.86,px=x+Math.cos(a)*rx*d,py=y+Math.sin(a)*ry*d,s=7+r()*13;fill(ell(px+5,py+6,s,s*.9,0,7),C.INK,{seed:k+i,amp:2});fill(ell(px,py,s,s*.9,0,7),r()<.3?C.SAGE:C.NIGHT,{seed:k+i+9,amp:2})}});
  rim(Q,C.GOLD,Math.min(16,rx*.1),[-.7,-.7],{seed:i+5});outline(Q,3.6,{seed:i+6});
  if(rx>200){const r=rng(i*5+1);for(let k=0;k<13;k++){const a=.5+r()*1.3,d=.62+r()*.22,px=x+Math.cos(a)*rx*d*(i%2?1:-1),py=y+Math.sin(a)*ry*d*(i%2?-1:1);at(px,py,1,()=>{fill(box(-11,-8,24,17),C.INK,{seed:k,amp:.6});fill(box(-13,-11,23,8),k%3?C.CREAM:C.GOLD,{seed:k,amp:.6});fill(box(-13,-3,23,8),k%3?C.SAGE:C.SKIN,{seed:k,amp:.6})},r()*1.2-.6)}}}
function S_isl(t,T){SURF=t;const z=lerp(1.75,.44,io(t/(T+.35)));const ux=.785,uy=-.62,fx=820+t*58*ux,fy=700+t*58*uy;const cx=lerp(fx+10,960,io(t/T)),cy=lerp(fy-10,540,io(t/T));
  cam(cx,cy,z,()=>{ctx.fillStyle=C.SEA;ctx.fillRect(-3500,-3000,9000,7000);
   for(let i=0;i<26;i++){const x=-1900+h1(i)*5700,y=-1200+h1(i+50)*3500;fill(ell(x,y,300+h1(i+9)*420,90+h1(i+3)*120,-.5,10),C.SEA2,{seed:i,amp:12})}
   for(let i=0;i<330;i++){const x=-1900+h1(i*3+1)*5700,y=-1200+h1(i*3+2)*3500;const v=vn(t*1.2+i*.31,i);if(v>.3)continue;dash(x+t*10,y,26+h1(i)*58,3+h1(i+7)*3.4,h1(i+70)<.72?C.SEA3:C.GOLD,-.42)}
   ISL.forEach((a,i)=>isleTop(a[0],a[1],a[2],a[3],i*17+2));
   // small boats
   [[1180,1120,.5],[260,560,-2.4],[1400,-60,2.5],[2300,620,.9],[-300,80,-.3]].forEach((b,i)=>{const X=b[0]+Math.cos(b[2])*t*20,Y=b[1]+Math.sin(b[2])*t*20;at(X,Y,1,()=>{dry([[-130,0],[-70,0],[-16,0]],12,C.CREAM,{seed:i,d:.5});fill([[30,0],[10,-8],[-18,-7],[-18,7],[10,8]],C.CREAM,{seed:i,amp:.5})},b[2])});
   const an=Math.atan2(uy,ux);at(fx,fy,1,()=>{
     // wake
     for(const s of[-1,1]){dry([[120,s*10],[0,s*48],[-180,s*112],[-420,s*188],[-760,s*286]],34,C.CREAM,{seed:200+s,d:.62,run:60});dry([[60,s*22],[-120,s*70],[-380,s*132],[-700,s*200]],22,C.SEA3,{seed:210+s,d:.5})}
     dry([[-130,0],[-300,2],[-560,-4],[-980,6]],52,C.CREAM,{seed:220,d:.56,run:90});dry([[-130,0],[-420,0],[-760,0]],30,C.SEA3,{seed:221,d:.5});
     fill([[176,16],[130,62],[-120,66],[-150,20]],C.INK,{seed:222});
     shape([[172,0],[146,-28],[92,-43],[-128,-43,1],[-146,-30],[-146,30],[-128,43,1],[92,43],[146,28]],C.SAGE,{seed:223,ink:5,rim:[C.AMBER,13,[-.1,-1]]});
     shape(box(-112,-33,186,66),C.CREAM,{seed:224,ink:4,in:()=>fill(box(-120,2,210,40),C.AMBER,{seed:225})});shape(box(-96,-26,64,52),C.OLV,{seed:226,ink:3.6});for(let k=0;k<6;k++)fill(box(-90,-21+k*8,52,3.4),C.CREAM,{seed:230+k,amp:.5});
     shape(ell(6,0,17,17,0,10),C.HOT,{seed:240,ink:4});fill(ell(8,0,8,8,0,8),C.INK,{seed:241,amp:.5});shape(box(36,-30,26,60),C.OLV,{seed:242,ink:3.6});ink([[100,-18],[124,0],[100,18]],3.6,{seed:243});
     for(let k=0;k<4;k++){const q=vn(t*.8+k,60+k)*7;fill(ell(-24+k*9+q,-24+k*15,5,5,0,6),k%2?C.SKIN:C.DARK,{seed:250+k,amp:.4})}ink([[49+Math.cos(t*6)*13,Math.sin(t*6)*13],[49-Math.cos(t*6)*13,-Math.sin(t*6)*13]],3,{seed:260});
     at(112,0,1,()=>catTop(t,.74),Math.sin(t*1.7)*.35)},an);
   for(let k=0;k<8;k++){const u=(t*.5+k/8)%1;fill(ell(fx-ux*u*150-18*u,fy-uy*u*150-26*u,6+u*19,6+u*16,0,8),'rgba(245,236,210,'+(.5*(1-u)).toFixed(2)+')',{seed:270+k,amp:2})}
   // gulls below the camera, with shadows on the water
   [[520,1060,0],[440,980,1.1],[1540,180,2.2],[1700,560,3.1],[250,330,4]].forEach((g,i)=>{const X=g[0]+t*150*(.8+.1*i),Y=g[1]-t*96,f=Math.sin(t*10+g[2]);at(X+26,Y+44,1,()=>fill([[0,-34*(.7+.3*f)],[10,0],[0,34*(.7+.3*f)],[-8,0]],C.INK,{seed:i,amp:1}),-.57);at(X,Y,1,()=>{fill([[-4,-46*(.65+.35*f),1],[10,-16],[24,0],[10,16],[-4,46*(.65+.35*f),1],[0,12],[-24,0],[0,-12]],C.CREAM,{seed:i+5,amp:.8})},-.57)});
   for(const[x,y,l,h,v,sd]of[[300,1250,1500,190,120,3],[2300,420,1300,170,90,9],[-500,300,1100,150,110,14],[1900,-500,1500,200,100,20],[700,-620,1300,170,90,27],[2900,1500,1500,200,100,33],[-1000,1500,1500,210,120,41]]){const X=x+t*v,Y=y-t*v*.3;torn(X+70,Y+110,l,h,-.3,'rgba(12,15,7,.28)',sd,{line:0});torn(X,Y,l,h,-.3,'#e9dcae',sd)}})}
// ---------- 4 downhill to the sea ----------
function S_road(t,T){cam(960,540-t*5,1.03+t*.016,()=>{sky('#c6b04e','#f3e3ae',0,420);const hz=404;fill(ell(820,250,92,92,0,18),'#fbf3da',{seed:2,amp:1});
  clouds(t,[[1420,120,1200,130,C.CLOUD,30,5],[420,150,1000,110,C.CLOUD,26,12],[1000,290,720,64,'#c3c766',20,19],[1780,270,520,56,C.CLOUD,24,26]],-.2);
  island(360,hz,560,110,41,C.SEA3);island(960,hz,420,132,42,C.SEA3,{pw:1.5});island(1660,hz,640,150,43,C.SEA3);
  fill([[-200,hz,1],[2200,hz,1],[2200,760,1],[-200,760,1]],C.SEA3,{seed:44,amp:1});fill([[-200,hz+54,1],[700,hz+46],[1400,hz+60],[2200,hz+48,1],[2200,760,1],[-200,760,1]],C.SEA2,{seed:47,amp:5});for(let i=0;i<46;i++)dash(h1(i)*2100-60+vn(t*.9+i,i)*26,hz+8+i*i*.07,60+i*3,3+i*.06,i%3?C.CREAM:C.SEA3);
  island(1010,hz+46,300,62,46,C.MOSS,{lit:C.GOLD,lw:10,dir:[.6,-.7]});at(640+t*24,hz+70+Math.sin(t*3),.34,()=>ferrySide());
  fill([[-200,500,1],[300,520],[700,548],[1000,566],[1300,546],[1700,516],[2200,500,1],[2200,1300,1],[-200,1300,1]],C.MOSS,{seed:48,amp:5});
  // terraces left and right
  const terr=(L,sd)=>{for(let k=0;k<7;k++){const u=k/6,y=lerp(520,1020,Math.pow(u,1.35)),y2=lerp(520,1020,Math.pow((k+1)/6,1.35)),e=lerp(70,760,Math.pow(u,1.1));const X=q=>L?q:1920-q;const P=[[X(-260),y-60+18*vn(k,sd)],[X(lerp(560,300,u)*.5),y-22+20*vn(k*2,sd+1)],[X(lerp(850,500,u)),y+14*vn(k*3,sd+2)],[X(lerp(868,420,u)),y2+34,1],[X(-260),y2+90,1]];
      const Q=fill(P,k%2?C.OLV:C.SAGE,{seed:sd+k,amp:4});clip(Q,()=>{const top=smooth([P[0],P[1],P[2]],false);{const A=top.map(p=>[p[0],p[1]+(16+u*40)]),z=[];for(let j=0;j<A.length;j+=5)z.push([A[j][0],A[j][1]+((j/5)%2?-5-u*9:6+u*12),1]);fill([...z,[X(868),y2+60,1],[X(-260),y2+90,1]],k%2?'#465030':'#6c7640',{seed:sd+k+3,amp:1})}
        const N=30;for(let j=0;j<N;j++){const a=top[Math.floor(h1(sd+j*7+k)*(top.length-1))],yy=a[1]+h1(j+k*9+sd)*(y2-y+30);const wv=Math.pow(Math.max(0,Math.sin(a[0]*.0052-t*4.2+k*.5)),3);dash(a[0]+wv*9,yy,(10+u*26)*(1+wv*.5),2+u*3+wv*2,wv>.5?C.CREAM:(L?C.GOLD:C.AMBER),-1.35+wv*.75+vn(t*1.3+j,j)*.15)}
        rim(Q,L?C.AMBER:C.CREAM,7+u*9,[0,-1],{seed:sd+k+40})});inkQ(smooth([P[0],P[1],P[2]],false),3+u*3,{seed:sd+k+60});
      // stone wall
      const W0=smooth([P[0],P[1],P[2]],false).map(p=>[p[0],p[1]-2-u*12]);}};
  terr(true,110);terr(false,150);
  // road
  const R=[[962,548,1],[930,610],[820,720],[610,880],[250,1180,1],[1750,1180,1],[1310,880],[1110,720],[1024,610],[1006,548,1]];
  shape(R,C.MOSS,{seed:170,ink:6,amp:3,in:()=>{fill([[1004,520,1],[1086,660],[1240,840],[1640,1180,1],[1180,1180,1],[1060,860],[1000,640]],C.OLV,{seed:171,amp:5});
    for(let i=0;i<11;i++){let u=((i/11+t*.34)%1);u=u*u;const y=lerp(556,1150,u),x=lerp(984,1000,u);fill([[x-3-u*12,y,1],[x+3+u*12,y,1],[x+5+u*20,y+10+u*90,1],[x-5-u*16,y+10+u*90,1]],C.CREAM,{seed:172+i,amp:1.5})}
    for(let i=0;i<26;i++){let u=((h1(i+30)+t*.34)%1);u=u*u;dash(lerp(984,1000,u)+(h1(i)-.5)*lerp(60,1200,u),lerp(556,1150,u),8+u*80,2+u*5,i%2?C.NIGHT:C.SAGE,1.4+(h1(i)-.5)*-1.4)}}});
  // guard wall and roadside grass
  for(let i=0;i<5;i++){const u=i/4;}
  // tiny things far off: a farmer in the terraces, a cyclist on the coast road
  at(420,700,.9,()=>{const q=Math.sin(t*2.4)*.16;limb([[0,0],[-4,-34]],20,16,C.SEA2,{seed:181,ink:2.6});at(-4,-34,1,()=>{limb([[0,0],[26,-22]],22,17,C.CREAM,{seed:182,ink:2.6});fill([[14,-34],[38,-50],[60,-30],[38,-30]],C.AMBER,{seed:183,amp:.7});limb([[20,-16],[34,12]],8,6,C.SKIN,{seed:184,ink:2})},q)});
  const A=.62,o1=oliveRoad(t,A),run=io((t-1.25)/.5),sc=lerp(1.3,1.18,t/1.3)*(t<1.3?1:lerp(1,.6,ei((t-1.3)/2.2)*.4+.6*clamp((t-1.3)/2.2))),x=lerp(1010,1000,t/T)+Math.sin(t*1.6)*6,y=556+(lerp(962,944,t/1.3)-556)*(t<1.3?1:Math.pow(sc/1.18,1.02));
  const P=t*1.9+Math.max(0,t-1.3)*1.5;
  if(t<A+.55){at(x,y,sc,()=>{fill([[-92,-6],[-40,-22],[40,-78],[110,-92],[150,-70],[120,-30],[40,6],[-50,14]],C.INK,{seed:180,amp:1.5});catAway({t,p:P,fx:t<A+.1?.15:.95,hy:-pulse(t,A,.5)*10,earR:pulse(t,A+.1,.35)*.7,earL:pulse(t,A+.1,.35)*-.2})});if(o1)olive(...o1)}
  else{if(o1)olive(...o1);at(x,y,sc,()=>{fill([[-92,-6],[-40,-22],[40,-78],[110,-92],[150,-70],[120,-30],[40,6],[-50,14]],C.INK,{seed:180,amp:1.5});catAway({t:t*1.25,p:P,fx:lerp(.9,0,run),hy:run*10,earL:-.1,earR:.1})})}
  });
  cam(960+t*10,540,1.04+t*.03,()=>{const sw=Math.sin(t*1.9)*6;
    oliveBranch(2000,-40,[[2010,-60],[1820,90+sw],[1610,150+sw*2+pulse(t,.6,.5)*-26],[1400,260+sw*3+pulse(t,.6,.5)*-44]],t,7);oliveBranch(0,0,[[2040,330],[1880,420+sw],[1760,540+sw*2]],t,8)});
  for(let i=0;i<3;i++){const u=t-.62-i*.35;if(u>0)at(1500-u*120-i*60+Math.sin(u*5+i)*26,260+u*190+i*20,1,()=>fill([[-22,0,1],[0,-7],[22,0,1],[0,7]],i%2?C.SAGE:C.DARK,{seed:i,amp:.7}),u*3+i)}
  butterfly(700+t*130+Math.sin(t*6)*26,520-t*30+Math.sin(t*8.6)*24,1.1,t)}
function oliveRoad(t,A){const u=t-A;if(u<0)return null;const H=[[1500,250],[1230,930,.52],[1140,800,.44],[1085,700,.38],[1052,630,.34],[1032,594,.3],[1018,574,.3]];let a=0;for(let i=1;i<H.length;i++){const d=H[i][2];if(u<a+d||i==H.length-1){const q=clamp((u-a)/d),p0=H[i-1],p1=H[i],k=i==1?0:lerp(120,14,(i-1)/5);const x=lerp(p0[0],p1[0],q),y=i==1?lerp(p0[1],p1[1],q*q):lerp(p0[1],p1[1],q)-Math.sin(q*Math.PI)*k;return[x,y-12,lerp(26,5,clamp((a+d*q-.52)/1.7)),u*-9]}a+=d}}
function butterfly(x,y,s,t){const f=Math.abs(Math.sin(t*16))*.85+.15;at(x,y,s,()=>{for(const k of[-1,1]){fill([[0,0,1],[k*26*f,-26],[k*36*f,-8],[k*20*f,6]],C.CREAM,{seed:1+k,amp:.6,step:4});fill([[0,2,1],[k*20*f,8],[k*18*f,24],[k*4*f,16]],C.HOT,{seed:4+k,amp:.6,step:4})}ink([[0,-8],[0,14]],4,{seed:7})},Math.sin(t*5)*.3)}
function oliveBranch(_,__,P,t,seed){const Q=smooth(P,false,8),N=normals(Q,false),L=N[N.length-1][2];limb(P,17,5,C.INK,{seed,ink:0});for(let d=30,i=0;d<L;d+=23,i++){let k=N.findIndex(n=>n[2]>=d);if(k<0)break;for(const s of[-1,1]){const a=Math.atan2(N[k][1],N[k][0])+(s>0?Math.PI:0)+s*-.75+vn(t*1.4+i*.5,seed+i)*.12,l=74+h1(i*3+s+seed)*34;at(Q[k][0],Q[k][1],1,()=>{const F=fill([[0,0],[l*.3,-10],[l*.7,-9],[l,0],[l*.7,8],[l*.3,9]],s>0?C.INK:C.DARK,{seed:i+seed,amp:1});ink([[6,0],[l*.9,0]],2.4,{seed:i,col:C.SAGE});if(s>0&&i%2)rim(F,C.SAGE,5,[0,-1],{seed:i})},a)}
    if(i%4==2)at(Q[k][0]+6,Q[k][1]+30,1,()=>{const F=fill(ell(0,0,15,20,.2,9),C.HOT,{seed:i,amp:1});clip(F,()=>fill(ell(-9,6,14,20,.2,9),C.HOTD,{seed:i+1,amp:1}));outline(F,3.4,{seed:i+2})})}}
