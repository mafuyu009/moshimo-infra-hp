// ---------- shared props ----------
function ferrySide(o={}){ // facing right, origin on the waterline
  const d=o.d||C.DARK;shape([[-150,-34,1],[120,-38,1],[166,-46,1],[140,8,1],[-138,8,1]],d,{seed:4,ink:0,rim:[o.l||C.GOLD,10,[.9,-.5]]});
  fill(box(-128,-66,232,30),o.b||C.OLV,{seed:5,amp:1.5});fill(box(-112,-94,186,28),o.b2||C.SAGE,{seed:6,amp:1.5});fill(corners([[30,-120],[74,-120],[84,-94],[24,-94]]),o.b||C.OLV,{seed:7,amp:1});
  fill(corners([[-84,-132],[-48,-132],[-44,-94],[-90,-94]]),C.HOT,{seed:8,amp:1});fill(box(-86,-134,40,9),C.INK,{seed:8,amp:.6});
  for(let i=0;i<10;i++)fill(box(-118+i*21,-59,11,12),C.AMBER,{seed:20+i,amp:.6});for(let i=0;i<6;i++)fill(box(-100+i*28,-87,16,11),C.CREAM,{seed:40+i,amp:.6});
  fill(box(36,-113,38,9),C.AMBER,{seed:60,amp:.6});ink([[52,-120],[52,-160]],3,{seed:61});ink([[-130,-66],[-130,-84],[-112,-84]],2.5,{seed:62});ink([[104,-38],[104,-58],[128,-58],[130,-40]],2.5,{seed:63})}
function bird(x,y,s,f){at(x,y,s,()=>{const k=f;ink([[-34,-10*k],[-16,-16*k],[0,0],[16,-16*k],[34,-10*k]],6,{seed:3,t0:.1,t1:.1})})}
// traveller's straw hat + profile head, facing right, head centre at 0,0
function headProfile(t,o={}){const sw=Math.sin(t*5.2),lit=C.SKIN,sh=C.RUST,wind=o.wind??1;
  // ponytail
  const tail=[[-58,52],[-120,70+sw*8],[-190,66+Math.sin(t*5.2-1)*20],[-262,92+Math.sin(t*5.2-2)*32]];
  if(wind){limb(tail,64,8,C.INK,{seed:31,ink:0,amp:4});for(let i=0;i<5;i++)ink([[-60,40+i*9],[-130,56+i*9+sw*9],[-205,62+i*9+Math.sin(t*5.2-1.2)*22],[-250-i*9,70+i*12+Math.sin(t*5.2-2.2)*34]],3.2,{seed:35+i,t1:.05});dry([[-80,54],[-140,62+sw*8],[-215,78+Math.sin(t*5.2-1.4)*24]],16,C.SAGE,{seed:44,d:.32})}
  // neck
  fill([[-44,60,1],[44,112],[40,176],[64,240,1],[-64,240,1],[-50,150]],sh,{seed:32});
  // face
  const F=[[66,-80,1],[83,-50],[84,-28],[78,-10],[91,11],[107,29],[102,38],[88,42],[90,51],[99,59],[91,66],[97,75],[85,84],[88,101],[73,119],[36,115],[0,94],[-28,64],[-44,20],[-40,-60,1]];
  const Q=shape(F,lit,{seed:33,amp:.9,ink:0,rim:[C.AMBER,9,[.95,.1],.45],in:()=>{fill([[-60,-90,1],[130,-90,1],[130,12,1],[84,14],[52,20],[20,40],[6,70],[14,110],[30,140,1],[-80,150,1]],sh,{seed:34,amp:2});
    fill(ell(56,46,15,8,.15),'#cc8350',{seed:37,amp:1.5})}});
  ink([[84,-36],[78,-10],[91,11],[107,29],[102,38],[88,42]],4.2,{seed:38,t0:.4});ink([[88,42],[90,51],[99,59],[90,66],[97,75],[85,84],[88,101],[73,119],[36,115],[4,97]],4.2,{seed:39,t1:.12});
  fill([[90,66],[80,65],[88,57],[98,59]],C.RUST,{seed:140,amp:.4});fill([[90,67],[82,67],[88,76],[96,75]],'#a45b3b',{seed:141,amp:.4});
  ink([[92,66],[78,66],[68,60-(o.smile||0)*5]],3.6,{seed:40,t0:.3,t1:.08});
  if(o.blink)ink([[40,9],[54,15],[70,11]],5,{seed:41});else{fill([[46,8],[58,-1],[70,2],[69,11],[56,13]],C.CREAM,{seed:42,amp:.4});fill(ell(63,6,5.4,7),C.INK,{seed:43,amp:.3});ink([[36,9],[46,1],[59,-5],[74,0]],5.6,{seed:41,t0:.15});ink([[40,8],[33,4]],3,{seed:142})}
  ink([[38,-20],[54,-28],[76,-24]],5,{seed:45,t0:.15,t1:.3});
  // hair at side
  fill([[-46,-84,1],[40,-84,1],[30,-50],[14,-16],[8,24],[-8,56],[-34,76],[-62,66],[-72,10],[-66,-50]],C.INK,{seed:46});dry([[-40,-50],[-46,0],[-44,50]],22,C.OLV,{seed:47,d:.4});
  ink([[10,-14],[13,22],[4,58],[9+sw*3,92]],3.6,{seed:48,t1:.05});fill(ell(-16,26,12,19,-.15),'#8a5233',{seed:49,amp:.8});ink([[-12,10],[-26,16],[-22,40],[-10,44]],3.4,{seed:50});
  // hat
  const hr=o.hat||0;at(-4,-60,1,()=>{shape([[-92,8],[-90,-60],[-62,-104],[0,-112],[58,-100],[82,-56],[86,4]],C.AMBER,{seed:51,ink:4.6,rim:[C.CREAM,26,[.9,-.5]],in:()=>{fill([[-110,20,1],[-110,-120,1],[-30,-120],[-44,-60],[-30,20,1]],C.GOLD,{seed:52});scrib(-95,-110,190,120,.06,C.SAGE,{seed:53,gap:13,d:.28,g:2.6});fill([[-110,-26,1],[0,-18],[100,-30,1],[100,6,1],[0,16],[-110,8,1]],C.NIGHT,{seed:54})}});
    shape([[-196,10],[-120,-14],[0,-2],[100,-16],[176,4],[150,20],[60,22],[-40,30],[-150,34]],C.GOLD,{seed:55,ink:5,in:()=>{fill([[-210,18,1],[-100,14],[20,16],[190,6,1],[190,50,1],[-210,50,1]],C.SAGE,{seed:56});dry([[-170,8],[-40,8],[150,2]],16,C.AMBER,{seed:57,d:.45})}})},hr)}
function scarf(t,o={}){const a=(k,p)=>Math.sin(t*6-p)*k; // knot + two streaming tails to the left
  limb([[-40,196],[-120,190+a(10,.4)],[-214,214+a(24,1.3)],[-320,196+a(38,2.3)]],50,74,C.HOT,{seed:71,ink:4.6,flat:true,in:()=>{dry([[-60,210],[-140,206+a(10,.4)],[-240,232+a(24,1.3)],[-330,220+a(38,2.3)]],26,C.HOTD,{seed:72,d:.6})}});
  limb([[-40,206],[-96,236+a(9,.8)],[-170,262+a(20,1.8)],[-236,300+a(30,2.8)]],44,56,C.HOTD,{seed:73,ink:4.6,flat:true});
  shape([[-74,150],[-20,140],[40,150],[74,142],[88,176],[70,214],[10,236],[-54,226],[-82,190]],C.HOT,{seed:74,ink:4.8,in:()=>{fill([[-90,170,1],[-40,190],[20,206],[80,190,1],[90,240,1],[-90,240,1]],C.HOTD,{seed:75});ink([[-66,166],[-10,178],[60,162]],4,{seed:76});ink([[-56,196],[0,206],[60,186]],3.6,{seed:77})}})}
// ---------- 1 the sea ----------
function S_sea(t,T){cam(960+t*6,540-t*3,1.02+t*.011,()=>{bg(C.OLV);
  fill([[-200,-200,1],[2200,-200,1],[2200,150],[1700,120],[1250,210],[760,150],[300,230],[-200,170]],C.MOSS,{seed:1,amp:9});
  const sx=1240,sy=452;fill(ell(sx,sy,470,430,0,18),C.SAGE,{seed:2,amp:8});fill(ell(sx,sy,326,312,0,16),C.GOLD,{seed:3,amp:6});fill(ell(sx,sy,196,196,0,16),C.CREAM,{seed:4,amp:3});
  dry([[300,262],[760,236],[1180,268],[1600,246],[2020,270]],44,C.MOSS,{seed:5,d:.42,run:180});dry([[880,344],[1260,330],[1560,350],[1900,338]],30,C.OLV,{seed:6,d:.5,run:200});dry([[-40,360],[260,340],[640,366]],36,C.MOSS,{seed:7,d:.4,run:160});dry([[1330,408],[1620,396],[1980,420]],20,C.OLV,{seed:8,d:.5,run:180});
  const hz=612;island(260,hz,640,120,11,C.SEA3,{pw:1.3});island(1640,hz,620,150,12,C.SEA3,{sk:1.3});island(960,hz,360,66,13,C.SEA3);island(1180,hz,210,92,16,C.SEA3,{pw:1.6});
  // water
  fill([[-200,hz,1],[2200,hz,1],[2200,1400,1],[-200,1400,1]],C.SEA2,{seed:20,amp:1});fill([[-200,760,1],[500,742],[1100,764],[2200,746,1],[2200,1400,1],[-200,1400,1]],C.SEA,{seed:21,amp:8});
  for(let i=0;i<34;i++){const u=i/34,y=hz+10+Math.pow(u,1.5)*440;dash(h1(i*3+5)*2100-60+vn(t*.5+i,i)*24,y,90+u*220,2+u*6,u<.35?C.SEA3:C.SEA2)}
  glitter(sx,hz+6,1100,u=>150+u*210,C.GOLD,{t:t*1.6,seed:41,g0:9,g1:34,w0:4,w1:17,n:3});glitter(sx,hz+4,1080,u=>70+u*100,C.CREAM,{t:t*1.9,seed:42,g0:10,g1:36,w0:4,w1:13,n:2,gapAt:.2});
  island(560,hz+22,620,206,14,C.MOSS,{lit:C.GOLD,lw:20,sk:.86,tex:C.NIGHT,dir:[.9,-.35]});island(1830,hz+30,700,250,15,C.NIGHT,{lit:C.SAGE,lw:14,dir:[-.95,-.3],tex:C.DARK,sk:1.15});
  // village lights
  for(let i=0;i<9;i++)dash(1620+i*26+h1(i)*10,hz+18-h1(i+4)*12,7,7,C.AMBER);
  const fx=850+t*52;dry([[fx-420,hz+74],[fx-240,hz+72],[fx-90,hz+70]],10,C.CREAM,{seed:25,d:.5});at(fx,hz+70,.98,()=>ferrySide());
  for(let i=0;i<5;i++)dash(fx-70+i*40+vn(t*3+i,9)*8,hz+86+i%2*9,70,5,C.DARK);
  });
  // near pine, slower parallax
  cam(960+t*16,540,1.03+t*.02,()=>{limb([[-160,40],[120,120],[360,96],[620,168]],60,14,C.INK,{seed:60,ink:0,kn:.4,amp:5});limb([[240,112],[330,210],[420,232]],26,10,C.INK,{seed:61,ink:0,kn:.3});
    const sw=Math.sin(t*1.7)*5;[[40,70,420,130],[330,64,360,110],[600,160,330,96],[420,262,250,80],[120,214,300,90]].forEach((p,i)=>pad(p[0],p[1],p[2],p[3],300+i,{col:C.INK,lit:C.OLV,mid:C.DARK,nl:34,sway:sw,ld:.5,dn:330}));
    shape([[-200,1010],[40,960],[300,990],[520,1050],[700,1180,1],[-200,1180,1]],C.INK,{seed:66,ink:0,rim:[C.SAGE,9,[.5,-.8]]})});
  const g=Math.sin(t*5);bird(1480+t*26,250-t*9,1,.6+.5*g);bird(1572+t*24,300-t*7,.7,.6+.5*Math.sin(t*5+1.6))}
// ---------- 2 on deck ----------
function S_deck(t,T){bg(C.GOLD);cam(960,540,1.02+t*.008,()=>{
  fill([[-200,-200,1],[2200,-200,1],[2200,60],[1700,120],[1300,70],[860,170],[420,130],[-200,230]],C.SAGE,{seed:1,amp:9});fill(ell(2010,420,560,360,0,16),C.AMBER,{seed:2,amp:8});
  dry([[300,210],[800,232],[1400,190],[2000,220]],40,C.SAGE,{seed:5,d:.45,run:190});dry([[700,330],[1200,350],[1900,330]],30,C.AMBER,{seed:6,d:.4,run:160});
  const hz=560,m=t*34;island(1150-m*.6,hz,520,120,21,C.SEA3);island(1830-m*.6,hz,460,92,22,C.SEA3);island(330-m*.6,hz,560,130,27,C.SEA3);
  fill([[-200,hz,1],[2200,hz,1],[2200,1300,1],[-200,1300,1]],C.SEA2,{seed:23,amp:1});
  glitter(1760,hz+6,960,u=>130+u*240,C.GOLD,{t:t*2,seed:43,g0:10,g1:34,w0:4,w1:16,n:3});glitter(1760,hz+6,900,u=>60+u*110,C.CREAM,{t:t*2.2,seed:44,g0:12,g1:38,w1:12,n:2,gapAt:.2});
  for(let i=0;i<22;i++){const u=i/22,x=((h1(i*7)*2400-m*(1.5+u*7))%2400+2400)%2400-200;dash(x,hz+14+u*u*400,110+u*240,3+u*8,i%3?C.SEA:C.SEA3)}
  island(1880-m*1.7,hz+26,760,214,24,C.MOSS,{lit:C.GOLD,lw:16,dir:[-.6,-.7],tex:C.NIGHT,sk:1.1});
  // superstructure behind her
  shape([[-60,-60,1],[250,-60,1],[268,1200,1],[-60,1200,1]],C.NIGHT,{seed:30,ink:0,rim:[C.GOLD,13,[1,0]],in:()=>{scrib(-60,0,340,1100,1.5,C.DARK,{seed:31,gap:30,d:.3})}});
  shape([[24,170],[60,140],[150,140],[184,172],[184,330],[150,362],[60,362],[24,330]],C.AMBER,{seed:33,ink:7,in:()=>{fill([[0,120,1],[90,120,1],[140,400,1],[0,400,1]],C.GOLD,{seed:34})}});ink([[24,250],[184,250]],6,{seed:35});
  ink([[-20,-20],[-10,1100]],6,{seed:36});for(let i=0;i<8;i++)dash(222,60+i*130,10,10,C.INK);
  // life ring
  const Q=fill(ell(118,600,98,98),C.CREAM,{seed:37});clip(Q,()=>{for(let k=0;k<4;k++){const a=k*Math.PI/2+.5;fill(corners([[118+Math.cos(a-.24)*20,600+Math.sin(a-.24)*20],[118+Math.cos(a-.24)*120,600+Math.sin(a-.24)*120],[118+Math.cos(a+.24)*120,600+Math.sin(a+.24)*120],[118+Math.cos(a+.24)*20,600+Math.sin(a+.24)*20]]),C.HOTD,{seed:38+k})}dry([[40,560],[36,640],[90,700]],30,C.SAGE,{seed:39,d:.5})});outline(Q,5.5,{seed:38});const q=fill(ell(118,600,50,50),C.NIGHT,{seed:42});outline(q,5,{seed:43});
  });
  const by=Math.sin(t*1.5)*5;
  cam(960,540-by,1.04+t*.012,()=>{
  // far rail
  const rail=(y,w,c,s)=>limb([[200,y+14],[960,y],[2060,y-20]],w,w,c,{seed:s,ink:4.6,amp:1.4,rim:[C.AMBER,w*.34,[.2,-1]]});
  for(let i=0;i<6;i++){const x=340+i*330;limb([[x,800],[x+2,1200]],17,17,C.OLV,{seed:80+i,ink:4,rim:[C.GOLD,7,[1,0]]})}rail(930,13,C.OLV,90);rail(1030,13,C.OLV,91);
  // her far arm
  // torso
  at(0,0,1,()=>{const x0=770,y0=380,s=1.42;
    shape([[x0-150,1200,1],[x0-176,900],[x0-150,740],[x0-90,664],[x0+10,640],[x0+96,668],[x0+150,740],[x0+170,860],[x0+150,1200,1]],C.OLV,{seed:61,ink:6,rim:[C.GOLD,34,[.95,-.25]],in:()=>{fill([[x0-220,600,1],[x0-40,640],[x0-20,800],[x0+30,1000],[x0+10,1220,1],[x0-220,1220,1]],C.MOSS,{seed:62,amp:5});scrib(x0-180,660,200,520,1.2,C.NIGHT,{seed:63,gap:20,d:.3})}});
    // backpack strap
    limb([[x0+56,668],[x0+84,760],[x0+62,900],[x0+20,1010]],30,26,C.DARK,{seed:64,ink:0,rim:[C.SAGE,7,[1,0]]});
    // near arm to rail
    limb([[x0-70,742],[x0-44,880],[x0+20,960],[x0+90,930]],112,80,C.OLV,{seed:65,ink:5.6,open:true,in:()=>dry([[x0-90,760],[x0-70,900],[x0+10,990]],50,C.MOSS,{seed:66,d:.6})});
    limb([[x0+84,926],[x0+190,880],[x0+300,826]],76,54,C.SKIN,{seed:67,ink:5.4,in:()=>dry([[x0+80,958],[x0+200,908],[x0+310,850]],30,C.RUST,{seed:68,d:.7})});
    limb([[x0+10,950],[x0+60,946],[x0+112,914]],96,90,C.OLV,{seed:69,ink:0});ink([[x0+96,872],[x0+118,912],[x0+126,956]],5.4,{seed:70});
    at(x0,y0,s,()=>{headProfile(t,{blink:t%3.1>1.5&&t%3.1<1.68,smile:io((t-1.6)/.8),hat:Math.sin(t*5.2)*.012});scarf(t)})});
  rail(812,30,C.SAGE,92);
  // hand over the rail
  at(1086,800,1.05,()=>{shape([[-30,-22],[16,-34],[62,-26],[86,-6],[84,30],[70,36],[60,34],[50,42],[36,38],[26,46],[10,40],[-2,44],[-18,34],[-34,14]],C.SKIN,{seed:95,ink:5,rim:[C.AMBER,10,[.2,-1]]});ink([[62,-4],[62,32]],3.6,{seed:96});ink([[38,-6],[38,36]],3.6,{seed:97});ink([[12,-4],[12,38]],3.6,{seed:98})})})}
// ---------- 3 from above ----------
const ISL=(()=>{const r=rng(5),A=[];const fixed=[[330,210,330,230],[1540,860,360,250],[1660,210,240,170],[700,-70,120,86]];const keep=[[1180,1120],[260,560],[1400,-60],[2300,620],[-300,80]];fixed.forEach(f=>A.push(f));let g=0;while(A.length<120&&g++<9000){const x=960+(r()-.5)*5400,y=540+(r()-.5)*3300,s=(A.length<40?60:34)+r()*r()*(A.length<40?290:120);if(keep.some(k=>Math.hypot(k[0]-x,k[1]-y)<s+190))continue;const u=clamp(((x-760)*.72-(y-800)*-.69)/1,-9e9,9e9);
  // keep the ferry lane (a line going up-right) clear
  const d=Math.abs((x-820)*.62+(y-700)*.785);if(d<s*1.15+(x<820?300+(820-x)*.1:120))continue;if(A.some(a=>Math.hypot(a[0]-x,(a[1]-y)*1.2)<a[2]+s+46))continue;A.push([x,y,s,s*(.6+.3*r())])}return A})();
function isleTop(x,y,rx,ry,i){const n=10,P=Array.from({length:n},(_,k)=>{const a=k/n*TAU,q=1+.26*vn(k*1.7,i*3+1);return[x+Math.cos(a)*rx*q,y+Math.sin(a)*ry*q]}),sc=(f,dx,dy)=>P.map(p=>[x+dx+(p[0]-x)*f,y+dy+(p[1]-y)*f]);
  fill(sc(1.13,10,14),C.INK,{seed:i,amp:3});fill(sc(1.1,0,0),C.SEA3,{seed:i+1,amp:5});fill(sc(1.03,0,0),C.AMBER,{seed:i+2,amp:3});
  const Q=fill(sc(.97,0,0),C.OLV,{seed:i+3,amp:3});clip(Q,()=>{fill(sc(.95,rx*.24,ry*.26),C.MOSS,{seed:i+4,amp:4});if(rx>90)for(let k=0;k<4;k++){const q=smooth(sc(.78-k*.18,rx*(-.06-.03*k),ry*(-.08-.02*k)),true);outline(rough(q,2,i+k),3,{seed:i+20+k,col:k%2?C.DARK:C.SAGE})}
    const r=rng(i*13+3),m=Math.round(rx*ry/1500);for(let k=0;k<m;k++){const a=r()*TAU,d=Math.sqrt(r())*.86,px=x+Math.cos(a)*rx*d,py=y+Math.sin(a)*ry*d,s=7+r()*13;fill(ell(px+5,py+6,s,s*.9,0,7),C.INK,{seed:k+i,amp:2});fill(ell(px,py,s,s*.9,0,7),r()<.3?C.SAGE:C.NIGHT,{seed:k+i+9,amp:2})}});
  rim(Q,C.GOLD,Math.min(16,rx*.1),[-.7,-.7],{seed:i+5});outline(Q,3.6,{seed:i+6});
  if(rx>200){const r=rng(i*5+1);for(let k=0;k<13;k++){const a=.5+r()*1.3,d=.62+r()*.22,px=x+Math.cos(a)*rx*d*(i%2?1:-1),py=y+Math.sin(a)*ry*d*(i%2?-1:1);at(px,py,1,()=>{fill(box(-11,-8,24,17),C.INK,{seed:k,amp:.6});fill(box(-13,-11,23,8),k%3?C.CREAM:C.GOLD,{seed:k,amp:.6});fill(box(-13,-3,23,8),k%3?C.SAGE:C.SKIN,{seed:k,amp:.6})},r()*1.2-.6)}}}
function S_isl(t,T){const z=lerp(1.75,.44,io(t/(T+.35)));const ux=.785,uy=-.62,fx=820+t*58*ux,fy=700+t*58*uy;const cx=lerp(fx+10,960,io(t/T)),cy=lerp(fy-10,540,io(t/T));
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
     for(let k=0;k<3;k++)fill(ell(-14+k*3,-23+k*23,4,4,0,6),C.DARK,{seed:250+k,amp:.4})},an)})}
// ---------- 4 downhill to the sea ----------
function bikeBack(t,o={}){const wob=Math.sin(t*4)*.03;at(0,0,1,()=>{
  // wheel
  fill(ell(0,-84,13,86,0,14),C.INK,{seed:1,amp:.8});ink([[0,-160],[0,-10]],3,{seed:101,col:C.OLV});
  limb([[-22,-84],[-26,-170],[-14,-240]],8,8,C.HOT,{seed:2,ink:3,amp:.6});limb([[22,-84],[26,-170],[14,-240]],8,8,C.HOT,{seed:102,ink:3,amp:.6});ink([[-30,-84],[30,-84]],8,{seed:103});
  fill(box(-9,-196,18,14),C.SKIN,{seed:104,amp:.5});
  const p=t*3.2,l=Math.sin(p)*22;
  // legs
  limb([[-20,-268],[-40,-190-l*.5],[-34,-96-l]],50,28,C.RUST,{seed:3,ink:4});limb([[20,-268],[40,-190+l*.5],[34,-96+l]],50,28,C.SKIN,{seed:4,ink:4,rim:[C.AMBER,8,[1,-.2]]});
  fill(ell(-38,-86-l,24,13,.1),C.CREAM,{seed:5,amp:1});fill(ell(38,-86+l,24,13,-.1),C.CREAM,{seed:6,amp:1});
  // rack box / skirt
  shape([[-58,-300],[-40,-336],[40,-336],[58,-300],[64,-226],[30,-206],[-30,-206],[-64,-226]],C.CREAM,{seed:7,ink:4.6,rim:[C.AMBER,16,[1,-.1]],in:()=>fill([[-80,-350,1],[-6,-350,1],[8,-190,1],[-80,-190,1]],C.SAGE,{seed:8})});
  // handlebars + arms
  limb([[-140,-296],[-84,-314],[0,-306],[84,-314],[140,-296]],13,13,C.INK,{seed:9,ink:0,amp:.8});
  limb([[-50,-430],[-96,-372],[-104,-304]],36,24,C.OLV,{seed:10,ink:4.4});limb([[50,-430],[96,-372],[104,-304]],36,24,C.OLV,{seed:11,ink:4.4,rim:[C.GOLD,9,[1,-.2]]});
  for(const q of[-1,1])shape(ell(q*106,-306,17,14,0,9),q<0?C.RUST:C.SKIN,{seed:120+q,ink:4,amp:.6});
  shape([[-54,-448],[0,-462],[54,-448],[62,-390],[46,-320],[-46,-320],[-62,-390]],C.OLV,{seed:12,ink:4.8,rim:[C.GOLD,14,[1,-.3]],in:()=>{fill([[-80,-470,1],[6,-470,1],[-4,-300,1],[-80,-300,1]],C.MOSS,{seed:13});shape([[-34,-430],[34,-430],[38,-350],[28,-334],[-28,-334],[-38,-350]],C.DARK,{seed:14,ink:3.4,rim:[C.SAGE,7,[1,-.3]]})}});
  // hair + scarf + hat
  const s=Math.sin(t*7)*14;
  limb([[0,-460],[6,-420+s*.3],[-4,-376+s*.6],[10,-340]],34,10,C.INK,{seed:16,ink:0,amp:2});
  fill([[-30,-506],[30,-506],[30,-462],[-30,-462]],C.INK,{seed:15,amp:1});limb([[4,-456],[84,-450+s],[136,-472-s],[196,-446+s*1.3]],28,42,C.HOT,{seed:18,ink:4,flat:true,in:()=>dry([[40,-444],[90,-436+s],[200,-436+s]],16,C.HOTD,{seed:19,d:.6})});
  shape([[-44,-470],[0,-480],[44,-470],[46,-448],[0,-436],[-46,-448]],C.HOT,{seed:17,ink:4});
  shape([[-44,-520],[-38,-566],[0,-582],[38,-566],[44,-520]],C.AMBER,{seed:20,ink:4.4,rim:[C.CREAM,14,[1,-.4]],in:()=>fill([[-60,-540,1],[60,-540,1],[60,-510,1],[-60,-510,1]],C.NIGHT,{seed:21})});
  shape([[-98,-518],[-50,-534],[50,-534],[98,-518],[50,-500],[-50,-500]],C.GOLD,{seed:22,ink:4.6,in:()=>dry([[-80,-522],[0,-528],[80,-520]],12,C.AMBER,{seed:23,d:.6})})},wob)}
function S_road(t,T){cam(960,540-t*5,1.03+t*.016,()=>{bg(C.AMBER);const hz=404;
  fill([[-200,-200,1],[2200,-200,1],[2200,120],[1500,90],[900,170],[300,110],[-200,160]],C.GOLD,{seed:1,amp:8});
  const cloud=(x,y,w,s)=>fill([[x-w/2,y],[x-w*.34,y-w*.1],[x-w*.14,y-w*.21],[x+w*.1,y-w*.17],[x+w*.3,y-w*.07],[x+w/2,y],[x,y+w*.025]],C.CREAM,{seed:s,amp:4});cloud(560-t*6,300,520,2);cloud(1380-t*8,218,640,3);cloud(1000-t*6,366,300,4);
  island(360,hz,560,110,41,C.SEA3);island(960,hz,420,132,42,C.SEA3,{pw:1.5});island(1660,hz,640,150,43,C.SEA3);
  fill([[-200,hz,1],[2200,hz,1],[2200,760,1],[-200,760,1]],C.SEA3,{seed:44,amp:1});fill([[-200,hz+54,1],[700,hz+46],[1400,hz+60],[2200,hz+48,1],[2200,760,1],[-200,760,1]],C.SEA2,{seed:47,amp:5});for(let i=0;i<46;i++)dash(h1(i)*2100-60+vn(t*.9+i,i)*26,hz+8+i*i*.07,60+i*3,3+i*.06,i%3?C.CREAM:C.SEA3);
  island(1010,hz+46,300,62,46,C.MOSS,{lit:C.GOLD,lw:10,dir:[.6,-.7]});at(640+t*16,hz+70,.34,()=>ferrySide());
  fill([[-200,500,1],[300,520],[700,548],[1000,566],[1300,546],[1700,516],[2200,500,1],[2200,1300,1],[-200,1300,1]],C.MOSS,{seed:48,amp:5});
  // terraces left and right
  const terr=(L,sd)=>{for(let k=0;k<7;k++){const u=k/6,y=lerp(520,1020,Math.pow(u,1.35)),y2=lerp(520,1020,Math.pow((k+1)/6,1.35)),e=lerp(70,760,Math.pow(u,1.1));const X=q=>L?q:1920-q;const P=[[X(-260),y-60+18*vn(k,sd)],[X(lerp(560,300,u)*.5),y-22+20*vn(k*2,sd+1)],[X(lerp(850,500,u)),y+14*vn(k*3,sd+2)],[X(lerp(868,420,u)),y2+34,1],[X(-260),y2+90,1]];
      const Q=fill(P,k%2?C.OLV:C.SAGE,{seed:sd+k,amp:4});clip(Q,()=>{const top=smooth([P[0],P[1],P[2]],false);for(let j=1;j<5;j++)inkQ(top.map(p=>[p[0],p[1]+j*(7+u*17)]),1.6+u*2,{col:k%2?C.MOSS:C.OLV,seed:sd+k*9+j});
        const N=40;for(let j=0;j<N;j++){const a=top[Math.floor(h1(sd+j*7+k)*(top.length-1))],yy=a[1]+h1(j+k*9+sd)*(y2-y+30);dash(a[0],yy,10+u*26,2+u*3,L?C.GOLD:C.AMBER,-1.35+vn(t*1.3+j,j)*.15)}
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
  const s=lerp(.98,.8,t/T),x=1060-t*9+Math.sin(t*1.6)*8,y=lerp(960,892,t/T);fill(ell(x-70*s,y-2,120*s,13*s),C.INK,{seed:180,amp:2});at(x,y,s*1.02,()=>bikeBack(t));
  });
  cam(960+t*10,540,1.04+t*.03,()=>{const sw=Math.sin(t*1.9)*6; // olive branch in the near corner
    oliveBranch(2000,-40,[[2010,-60],[1820,90],[1610,150],[1400,260]],t,7);oliveBranch(0,0,[[2040,330],[1880,420],[1760,540]],t,8)})}
function oliveBranch(_,__,P,t,seed){const Q=smooth(P,false,8),N=normals(Q,false),L=N[N.length-1][2];limb(P,17,5,C.INK,{seed,ink:0});for(let d=30,i=0;d<L;d+=23,i++){let k=N.findIndex(n=>n[2]>=d);if(k<0)break;for(const s of[-1,1]){const a=Math.atan2(N[k][1],N[k][0])+(s>0?Math.PI:0)+s*-.75+vn(t*1.4+i*.5,seed+i)*.12,l=74+h1(i*3+s+seed)*34;at(Q[k][0],Q[k][1],1,()=>{const F=fill([[0,0],[l*.3,-10],[l*.7,-9],[l,0],[l*.7,8],[l*.3,9]],s>0?C.INK:C.DARK,{seed:i+seed,amp:1});ink([[6,0],[l*.9,0]],2.4,{seed:i,col:C.SAGE});if(s>0&&i%2)rim(F,C.SAGE,5,[0,-1],{seed:i})},a)}
    if(i%4==2)at(Q[k][0]+6,Q[k][1]+30,1,()=>{const F=fill(ell(0,0,15,20,.2,9),C.HOT,{seed:i,amp:1});clip(F,()=>fill(ell(-9,6,14,20,.2,9),C.HOTD,{seed:i+1,amp:1}));outline(F,3.4,{seed:i+2})})}}
