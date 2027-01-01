// rounded tree crowns, row by row: a dark underside and a lit top edge
function woods(x,y,w,h,n,seed,cs=[C.MOSS,C.SAGE],k=1){const A=[];for(let i=0;i<n;i++)A.push([x+h1(i*3+seed*50)*w,y+(i+h1(i+seed*9))/n*h,h1(i*7+seed)]);for(const [X,Y,q] of A){const s=(15+q*26)*k*(.6+.6*(Y-y)/h),sd=Math.round(X),r=i=>.55+.5*h1(sd+i*3);
  ctx.globalAlpha=.62;ctx.beginPath();ctx.moveTo(X-s*1.5,Y);for(let i=0;i<4;i++){const a=X-s*1.5+i*s*.75,t=[.55,1,.9,.5][i]*r(i)*s;ctx.quadraticCurveTo(a+s*.02,Y-t*1.5,a+s*.42,Y-t*1.35);ctx.quadraticCurveTo(a+s*.74,Y-t*1.2,a+s*.75,i<3?Y-t*.55:Y)}ctx.closePath();ctx.fillStyle=cs[0];ctx.fill();
  if(q>.45){ctx.globalAlpha=.38;ctx.beginPath();const a=X+s*.1,t=r(1)*s;ctx.moveTo(a-s*.3,Y-t*1.1);ctx.quadraticCurveTo(a+s*.1,Y-t*1.55,a+s*.5,Y-t*.75);ctx.lineTo(a+s*.2,Y-t*.95);ctx.lineTo(a+s*.12,Y-t*.6);ctx.closePath();ctx.fillStyle=cs[1];ctx.fill()}}ctx.globalAlpha=1}
// ---------- 5 art on the shore ----------
function backHead(x,y,s,r,sd,tie){at(x,y,s,()=>{fill([[-40,40,1],[40,40,1],[48,130,1],[-48,130,1]],C.INK,{seed:sd+9,amp:1});shape([[-68,-6],[-62,-56],[-30,-88],[4,-94],[38,-86],[66,-52],[70,-4],[58,44],[30,76],[-30,76],[-56,44]],C.INK,{seed:sd,ink:0,rim:r});
  for(const q of[-1,1])shape(ell(q*70,10,10,19,q*.15,9),C.INK,{seed:sd+2+q,ink:0,rim:r,amp:.8});if(tie){for(let i=-2;i<=2;i++)ink([[i*24,-74+Math.abs(i)*8],[i*17,-30],[i*6,8]],2.6,{seed:sd+20+i,col:C.MOSS,t0:.1,t1:.1});shape([[-14,8],[16,8],[26,50],[20,100],[4,130],[-16,100],[-24,50]],C.INK,{seed:sd+4,ink:3,ic:C.MOSS,rim:r,amp:1})}})}
// ---------- 6 inside an old house ----------
function S_house(t,T){const op=io((t-.35)/1.5),gl=op*(1+.05*Math.sin(t*2.6));cam(960,548,1.02+t*.022,()=>{bg(C.DARK);
  // back room
  fill(box(420,170,1080,640),C.INK,{seed:1,amp:1});
  const X0=440,X1=1480;
  clip(box(X0,180,X1-X0,640).map(p=>p),()=>{
    scrib(X0,180,1040,420,1.52,C.NIGHT,{seed:2,gap:34,d:.28});
    // glow on the back wall
    fill(ell(960,430,430*gl,330*gl,0,16),'#20270f',{seed:3,amp:8});fill(ell(960,430,330*gl,262*gl,0,16),'#333d14',{seed:4,amp:7});
    fill(box(X0,640,1040,200),'#161a0c',{seed:5,amp:1});
    const fl=Math.sin(t*1.6)*7;
    // the work: a stack of suspended slats forming a sun
    const R=188;for(let i=0;i<13;i++){const on=eo((t-.85-Math.abs(i-6)*.07)/.5),wave=Math.max(0,Math.sin(t*3.4-i*.55))*clamp(t-1.7);if(on<=0)continue;const v=(i-6)/6.6,hw=Math.sqrt(1-v*v)*R*on,y=418+fl+v*R*lerp(.15,1,on),o=vn(i*1.3+t*.5,31)*15+wave*17;const q=box(960-hw+o,y-11,hw*2,21);shape(q,wave>.82?'#cfe052':i>8?C.HOTD:C.HOT,{seed:20+i,ink:0,amp:1.8,rim:['#e3ea85',6,[0,-1]]});}
    for(const dx of[-120,0,120])ink([[960+dx,170],[960+dx,418+fl-Math.sqrt(1-(dx/R)**2)*R]],2,{seed:40+dx,col:C.OLV,j:.3});
    for(let i=0;i<9;i++){const v=i/8,hw=Math.sqrt(1-(v*.9)**2)*R*1.05;dash(960+vn(t*1.8+i,50)*16,668+i*15,hw*2*(.8+.25*vn(t+i,51)),9,i%2?C.HOTD:C.HOT)}
  });
  // sliding paper doors
  const door=(x,s)=>{const w=522,y=176,h=640;const Q=shape(box(x,y,w,h),C.MOSS,{seed:60+s,ink:6,amp:1,in:()=>{fill(box(s?x:x+w-220*op-10,y,s?220*op+10:230,h),'#4d5a22',{seed:61+s,amp:5});scrib(x,y,w,h,1.5,C.NIGHT,{seed:62+s,gap:44,d:.22})}});
    for(let i=1;i<4;i++)limb([[x+w*i/4,y+6],[x+w*i/4,y+h-130]],9,9,C.INK,{seed:63+i+s,ink:0,amp:.8});for(let i=1;i<6;i++)limb([[x+6,y+i*88],[x+w-6,y+i*88]],8,8,C.INK,{seed:70+i+s,ink:0,amp:.8});fill(box(x,y+h-132,w,132),C.NIGHT,{seed:77+s,amp:1});
    limb([[x+8,y],[x+8,y+h]],20,20,C.INK,{seed:78+s,ink:0,amp:.8});limb([[x+w-8,y],[x+w-8,y+h]],20,20,C.INK,{seed:79+s,ink:0,amp:.8});
    const ex=s?x+9:x+w-9;ink([[ex,y+10],[ex,y+h-8]],5+3*op,{seed:80+s,col:C.HOT,j:.5});fill(ell(s?x+34:x+w-34,y+h-210,8,17,0,8),C.HOTD,{seed:81+s,amp:.5})};
  door(438-op*372,0);door(960+op*372,1);
  // floor: tatami with spill of light
  fill(corners([[-200,816],[2120,816],[2300,1300],[-400,1300]]),C.NIGHT,{seed:100,amp:1});
  const sp=372*op;if(op>.02){fill(corners([[960-sp,818],[960+sp,818],[960+sp*2.1,1240],[960-sp*2.1,1240]]),'#3c4719',{seed:101,amp:5});fill(corners([[960-sp*.55,818],[960+sp*.55,818],[960+sp*1.1,1240],[960-sp*1.1,1240]]),'#55651c',{seed:102,amp:7})}
  for(let i=-4;i<=4;i++)ink([[960+i*250,818],[960+i*470,1240]],6,{seed:103+i,col:C.INK});ink([[-100,930],[2000,930]],5,{seed:115});for(let i=0;i<60;i++)dash(h1(i)*1920,830+h1(i+70)*240,50+h1(i+8)*80,2.4,i%2?C.MOSS:C.DARK,0);
  // frame, posts, beams
  fill(box(-200,-200,2320,372),C.INK,{seed:120,amp:2});for(let i=0;i<5;i++)dry([[-100,20+i*34],[900,26+i*34],[2000,18+i*34]],12,C.NIGHT,{seed:121+i,d:.4,run:220});fill(box(-200,162,2320,16),C.MOSS,{seed:126,amp:1.4});fill(box(-200,812,2320,15),C.MOSS,{seed:127,amp:1.4});
  for(const[x,w,k]of[[-120,186,0],[1856,220,1]]){const q=shape(box(x,-60,w,1300),C.INK,{seed:130+k,ink:0,amp:2});clip(q,()=>{scrib(x,-60,w,1300,1.56,C.NIGHT,{seed:132+k,gap:26,d:.3});if(op>0)rim(q,C.HOTD,16*op,[k?-1:1,0],{seed:133+k})})}
  // the cat, its shadow stretched toward us
  const bx=1190,by=1086;if(op>.1)fill([[bx-104,by-4,1],[bx+104,by-4,1],[bx+250,by+230,1],[bx-60,by+230,1]],C.INK,{seed:139,amp:4});
  const tl=io((t-1.75)/.4)-io((t-2.55)/.35)*1.7;at(bx,by,1.42,()=>catBack({t,fx:-.32-.3*io((t-.55)/.4)+.35*io((t-2.5)/.35),tilt:tl*.15,hy:-7*io((t-.6)/.35),earL:pulses(t,[.55,2.2],.3)*-.7,earR:pulses(t,[.7,1.5,3.0],.24)*.9,rim:[C.HOT,3+8*op,[-.85,-.4],.12],ta:.42,tv:3.1}));
  // dust in the light, one moth
  for(let i=0;i<30;i++){const a=(t*.10*(1+h1(i))+h1(i+3))%1,x=720+h1(i+9)*620+Math.sin(t*1.3+i)*24,y=820-a*560;ctx.globalAlpha=op*clamp(Math.sin(a*Math.PI)*1.3)*(.5+.5*Math.sin(t*4+i*2));fill(ell(x,y,3+h1(i)*3,3+h1(i)*3,0,6),'#dfe98a',{seed:i,amp:.4,step:3});ctx.globalAlpha=1}
  if(t>1.3){const u=t-1.3,x=1330-u*190+Math.sin(u*7)*46,y=640-u*70+Math.cos(u*9)*40,f=Math.abs(Math.sin(t*26));at(x,y,1.1,()=>{for(const k of[-1,1])fill([[0,0,1],[k*20*(f*.8+.2),-13],[k*22*(f*.8+.2),6],[0,9,1]],C.CREAM,{seed:k+3,amp:.5,step:3})},Math.sin(u*6)*.5)}
  })}
// ---------- 7 Ritsurin: pond, moon bridge, pines ----------
const TR={big:[[[0,0],[-26,-90],[30,-190],[-16,-300],[40,-400]],[[-190,-170,300,62,[-6,-120]],[200,-236,290,64,[16,-180]],[-170,-314,270,62,[-4,-280]],[170,-380,230,58,[10,-330]],[20,-452,260,84]]],
 lean:[[[0,0],[60,-70],[150,-120],[270,-150],[400,-150]],[[120,-196,230,58,[110,-104]],[300,-226,260,62,[250,-146]],[470,-166,240,54,[390,-150]],[420,-262,150,46,[370,-160]]]],
 small:[[[0,0],[-14,-60],[18,-130],[6,-190]],[[-90,-96,170,42,[-6,-70]],[96,-132,170,42,[10,-100]],[0,-206,190,64]]]};
function bridge(cx,y,w,h,o={}){const n=18,top=arc(cx,y,w/2,h,Math.PI,TAU,n),und=arc(cx,y+8,w/2-44,h-36,TAU,Math.PI,n);
  const Q=shape([...top.map((p,i)=>i==0||i==n-1?[...p,1]:p),...und.map((p,i)=>i==0||i==n-1?[...p,1]:p)],o.c||C.SKIN,{seed:1,ink:5,rim:[C.AMBER,10,[.5,-.8]],in:()=>dry(und,26,C.RUST,{seed:2,d:.95})});
  for(let i=1;i<n-1;i++){ink([[top[i][0],top[i][1]+4],[top[i][0],top[i][1]-34]],5.5,{seed:3+i,t0:.9,t1:.9});}inkQ(smooth(top.map(p=>[p[0],p[1]-36]),false),8,{seed:30,col:C.RUST});inkQ(smooth(top.map(p=>[p[0],p[1]-39]),false),3,{seed:31,col:C.AMBER});inkQ(smooth(top.map(p=>[p[0],p[1]-18]),false),3.5,{seed:32});
  for(let i=0;i<4;i++){const x=cx+(-.3+i*.2)*w,yy=y+8-(h-36)*Math.sqrt(Math.max(0,1-((x-cx)/(w/2-44))**2));ink([[x,yy],[x,y+22]],7,{seed:40+i,t0:.9,t1:.9})}}
function boat(t,o={}){ // facing left
  const p=Math.sin(t*1.5);shape([[-250,-22],[-214,-10],[-120,4],[120,6],[214,-8],[244,-26],[226,14],[150,30],[-160,30],[-226,8]],C.RUST,{seed:1,ink:5,rim:[C.GOLD,9,[.5,-.8]]});ink([[-226,0],[-80,16],[120,18],[226,-2]],3.4,{seed:2});
  // boatman
  limb([[150,0],[146,-50],[152,-96]],44,38,C.NIGHT,{seed:3,ink:4});shape([[122,-96],[132,-166],[156,-176],[180,-162],[184,-92]],C.NIGHT,{seed:4,ink:4.4,rim:[C.GOLD,10,[1,-.3]]});limb([[166,-156],[196-p*8,-128],[206-p*16,-164]],20,13,C.NIGHT,{seed:5,ink:3.6});limb([[140,-156],[170-p*8,-112],[204-p*12,-112]],20,13,C.NIGHT,{seed:6,ink:3.6});
  limb([[222-p*26,-300],[206-p*14,-130],[184+p*16,80]],8,8,C.GOLD,{seed:7,ink:2.8,amp:.6});fill(ell(154,-196,17,20),C.SKIN,{seed:8,amp:.6});shape([[112,-200],[154,-236],[198,-200],[154,-194]],C.AMBER,{seed:9,ink:3.8,amp:.8,rim:[C.CREAM,7,[1,-.4]]});
  // passengers
  for(const[x,c,h,sd]of[[82,C.OLV,C.INK,10],[-14,C.CREAM,C.INK,20]]){const nd=Math.sin(t*1.7+sd)*3;shape([[x-34,6],[x-30,-54],[x-10,-74],[x+14,-74],[x+32,-52],[x+36,6]],c,{seed:sd,ink:4,rim:[C.AMBER,8,[1,-.3]],in:()=>fill([[x-50,-80,1],[x-4,-80,1],[x+2,10,1],[x-50,10,1]],c==C.CREAM?C.SAGE:C.MOSS,{seed:sd+1})});at(nd,0,1,()=>{fill(ell(x,-94,16,19),C.SKIN,{seed:sd+2,amp:.6});fill([[x-17,-96],[x-10,-116],[x+10,-116],[x+18,-96],[x+16,-78],[x+4,-96]],h,{seed:sd+3,amp:.7})})}
  // parasol, slowly turned by its handle
  const px=8,py=-204;limb([[18,-46],[px,py]],6,5,C.INK,{seed:31,ink:0,amp:.4});const P=[[px-122,py+44,1],[px-98,py+4],[px-50,py-30],[px,py-44],[px+50,py-30],[px+98,py+4],[px+122,py+44,1],[px+78,py+35],[px+40,py+46],[px,py+37],[px-40,py+46],[px-78,py+35]];
  shape(P,C.HOT,{seed:32,ink:4.6,rim:['#e0e880',13,[.7,-.7]],in:()=>{const sp=t*1.5;for(let i=0;i<10;i++){const a=(sp+i/10*TAU)%TAU-Math.PI/2,b2=a+TAU/20;if(Math.cos(a)<-.1&&Math.cos(b2)<-.1)continue;const X=q=>px+Math.sin(q)*124;fill([[px,py-46,1],[X(a),py+46,1],[X(b2),py+46,1]],C.HOTD,{seed:33+i,amp:.6});ink([[px,py-44],[px+Math.sin(a)*78,py-6],[X(a),py+44]],2.8,{seed:44+i})}}});
  // the cat leans over the bow
  if(o.cat)at(-166,-10,[-.35,.35],()=>catSide({t,p:0,g:0,wind:.15,ta:-2.3,tc:.2,tw:.22,tv:2.8,...o.cat}))}
function person(x,y,s,t,c,hat){at(x,y,s,()=>{const q=Math.sin(t*6);ink([[0,-26],[-q*9,-2]],7,{seed:1});ink([[0,-26],[q*9,-2]],7,{seed:2});fill([[-11,-62],[11,-62],[14,-22],[-14,-22]],c,{seed:3,amp:.7,step:4});fill(ell(0,-72,8,9,0,7),C.SKIN,{seed:4,amp:.4,step:3});fill(hat?[[-17,-74,1],[0,-88],[17,-74,1]]:[[-9,-74],[0,-84],[9,-74],[6,-70]],hat?C.AMBER:C.INK,{seed:5,amp:.5,step:3})})}
function heron(x,y,s,t,o={}){at(x,y,s,()=>{if(o.fly){const f=Math.sin(t*7);fill([[-10,-4],[-4,-80*f-10,1],[40,-60*f-14],[44,0]],C.CREAM,{seed:1,amp:1});fill([[-46,-4],[0,-12],[56,0],[0,12]],C.CREAM,{seed:2,amp:1});ink([[-40,-2],[-62,-20],[-54,-32],[-84,-28]],6,{seed:3,col:C.CREAM,t1:.3});ink([[50,0],[96,10]],4,{seed:4,col:C.SEA3});return}
  const dp=o.dip||0;ink([[-4,-44],[-6,0]],3.4,{seed:5});ink([[6,-44],[8,0]],3.4,{seed:6});fill([[-24,-62],[6,-76],[40,-54],[56,-36],[10,-40],[-18,-44]],C.CREAM,{seed:7,amp:1});fill([[10,-62],[44,-50],[56,-36],[18,-42]],C.SEA3,{seed:8,amp:.8});const hx=-34-dp*22,hy=-122+dp*104;ink([[-16,-60],[-34+dp*-12,-76+dp*16],[-14-dp*26,-100+dp*62],[hx,hy]],7.5,{seed:9,col:C.CREAM,t0:.9,t1:.6});ink([[hx+2,hy],[hx-26,hy+5+dp*10]],5,{seed:10,col:C.GOLD,t1:.1})})}
function rings(x,y,u,n=3,w=150){for(let i=0;i<n;i++){const q=u-i*.18;if(q<=0||q>=1)continue;const Q=smooth(ell(x,y,20+q*w,(20+q*w)*.24,0,12),true);outline(Q,5*(1-q)+.8,{seed:i+1,col:C.CREAM,k:3})}}
function garden(t,o={}){ // shared by the wide shot and the tea-house view
  const wy=650;sky('#9c8a35','#f0d488',0,520);fill(ell(1480,262,126,126,0,20),'#fbf0d2',{seed:3,amp:1});
  clouds(t,[[1560,110,1300,140,C.CLOUD,24,6],[1180,300,820,76,C.CLOUD,30,13],[300,90,900,110,C.CLOUD,20,20],[1940,300,600,80,C.CLOUD,22,27]],-.22);
  // Mt. Shiun
  const M=fill([[-200,660,1],[-200,250,1],[120,210],[420,150],[700,182],[960,270],[1240,330],[1560,390],[1860,360],[2200,420,1],[2200,660,1]],C.OLV,{seed:6,amp:5});clip(M,()=>{woods(-120,150,2240,520,260,7);rim(M,C.GOLD,16,[.5,-.8],{seed:8})});
  // tree line
  const T1=[[-200,670,1],[-200,520,1]];for(let i=0;i<=22;i++)T1.push([-60+i*98,526+44*vn(i*.9,61)+(i%2?-26:12)]);T1.push([2200,540,1],[2200,670,1]);const q=fill(T1,C.MOSS,{seed:9,amp:5});clip(q,()=>{rim(q,C.SAGE,14,[.5,-.8],{seed:10});woods(-120,520,2240,130,90,11,[C.NIGHT,C.OLV],.8)});
  // tea house roof on the far bank
  at(330,646,1.05,()=>{fill(box(-150,-92,300,92),C.NIGHT,{seed:12,amp:1});for(let i=0;i<5;i++)fill(box(-136+i*56,-74,46,56),i%2?C.AMBER:C.CREAM,{seed:13+i,amp:1});shape([[-204,-82,1],[-150,-112],[-78,-168,1],[78,-168,1],[150,-112],[204,-82,1]],C.DARK,{seed:18,ink:4,rim:[C.GOLD,8,[.5,-.8]]});ink([[-160,-14],[160,-14]],7,{seed:19})});
  // bank
  fill([[-200,640,1],[500,632],[900,646],[1400,634],[2200,646,1],[2200,690,1],[-200,690,1]],C.SAGE,{seed:20,amp:4});
  // water and reflections
  fill([[-200,wy+14,1],[700,wy+22],[1500,wy+12],[2200,wy+20,1],[2200,1400,1],[-200,1400,1]],C.SEA2,{seed:21,amp:3});
  ctx.save();ctx.beginPath();ctx.rect(-300,wy+18,2600,800);ctx.clip();
  for(let i=0;i<30;i++){const y=wy+22+i*9;dash(h1(i)*900-60+vn(t*.7+i,i)*14,y,520,13,C.MOSS);dash(600+h1(i+40)*1500+vn(t*.7+i,i+9)*14,y,i<14?420:180,11,i<14?C.OLV:C.SEA)}
  glitter(1480,wy+24,1080,u=>120+u*130,C.GOLD,{t:t*1.3,seed:22,g0:10,g1:30,w0:5,w1:15,n:3});glitter(1480,wy+24,1040,u=>56+u*50,C.CREAM,{t:t*1.5,seed:23,g0:13,g1:34,w0:4,w1:12,n:2,gapAt:.2});ctx.restore();
  for(const[x,w]of[[560,120],[610,70],[1310,150],[1390,80],[1750,110],[90,140]]){shape(arc(x,wy+30,w*.55,w*.36,Math.PI,TAU,8).concat([[x+w*.5,wy+40],[x-w*.5,wy+40]]),C.SEA3,{seed:x,ink:4,rim:[C.AMBER,9,[.5,-.8]]})}}
function S_rits(t,T){cam(930+t*11,560,1.03+t*.011,()=>{garden(t);const bx=930,by=664,bw=640,bh=206;
  // mirrored bridge
  ctx.save();ctx.beginPath();ctx.rect(300,by+22,1300,400);ctx.clip();for(let i=0;i<24;i++){const v=i/24,hw=Math.sqrt(1-v*v)*bw/2,y=by+24+v*bh*.92,j=vn(t*1.4+i*.6,71)*10;for(const s of[-1,1])dash(bx+s*(hw-16)+j,y,54+80*v,9,i%3?C.RUST:C.SKIN)}ctx.restore();
  bridge(bx,by+12,bw,bh);ctx.save();
  for(const[o,c,h,s]of[[0,C.CREAM,1,1],[-46,C.OLV,0,.94],[-250,C.SEA3,1,1]]){const X=bx-20+o+t*30,k=(X-bx)/(bw/2);if(Math.abs(k)<.97)person(X,by+8-bh*Math.sqrt(1-k*k)+4,s*.9,t+o,c,h)}ctx.restore();inkQ(smooth(arc(bx,by+12,bw/2,bh,Math.PI*1.03,TAU*.985,18).map(p=>[p[0],p[1]-36]),false),8,{seed:30,col:C.RUST});inkQ(smooth(arc(bx,by+12,bw/2,bh,Math.PI*1.03,TAU*.985,18).map(p=>[p[0],p[1]-18]),false),3.5,{seed:32});
  const sw=Math.sin(t*1.5)*3;
  tree(560,656,.62,81,TR.small[1],TR.small[0],{col:C.NIGHT,mid:C.MOSS,lit:C.SAGE,sway:sw});tree(1420,662,.92,82,TR.small[1],TR.small[0],{col:C.NIGHT,mid:C.MOSS,lit:C.GOLD,sway:sw});tree(1650,668,.78,83,TR.big[1],TR.big[0],{col:C.NIGHT,mid:C.MOSS,lit:C.GOLD,sway:sw});
  const x=1210-t*62,y=880+Math.sin(t*1.6)*3;
  for(let i=0;i<13;i++){const v=i/12;dash(x-10+vn(t*1.7+i,91)*10,y+36+i*9,(480-v*190)*(.8+.3*h1(i)),9,C.DARK)}for(let i=0;i<11;i++)dash(x-44+vn(t*1.9+i,92)*12,y+104+i*9,210*Math.sqrt(1-((i-5)/6)**2),8,i%2?C.HOT:C.HOTD);
  dry([[x+250,y+22],[x+420,y+30],[x+640,y+26]],14,C.CREAM,{seed:93,d:.4});dry([[x+250,y+34],[x+380,y+52],[x+560,y+66]],12,C.SEA3,{seed:94,d:.5});// carp under the bow, then one jumps
  const kx=x-430,ky=y+122;for(let i=0;i<4;i++){const a=t*(.9+.2*i)+i*1.7,X=kx+Math.cos(a)*(90+i*26),Y=ky+Math.sin(a)*(26+i*8);if(i==0&&t>1.75&&t<2.75)continue;ctx.globalAlpha=.8;at(X,Y,[1.15,.62],()=>at(0,0,1,()=>{const w=Math.sin(t*9+i)*7;fill([[38,0],[14,-10],[-22,-5+w*.3],[-50,-13+w,1],[-44,w],[-50,13+w,1],[-22,6+w*.3],[14,10]],i%2?C.CREAM:C.SKIN,{seed:i,amp:.8,step:4});fill(ell(6,0,13,6),i%2?C.SKIN:C.CREAM,{seed:i+4,amp:.8})},Math.atan2(Math.cos(a)*.5,-Math.sin(a))));ctx.globalAlpha=1}
  const J=1.9,ju=(t-J)/.62,jx=kx-40;if(ju>0&&ju<1){const X=jx-ju*120+60,Y=ky-Math.sin(ju*Math.PI)*190;at(X,Y,1.25,()=>{const w=Math.sin(t*20)*9;fill([[-44,0],[-16,-13],[24,-6],[54,-16+w,1],[46,w],[54,15+w,1],[22,8],[-14,13]],C.SKIN,{seed:2,amp:.8,step:4});fill([[-20,-8],[6,-9],[10,5],[-14,8]],C.CREAM,{seed:3,amp:.8});ink([[-44,0],[-16,-13],[24,-6]],3,{seed:4})},lerp(.9,-.9,ju))}
  for(let i=0;i<12;i++){const a=i<6?J+.02:J+.62,u=(t-a)/.5;if(u>0&&u<1){const q=(i%6-2.5)*26,bx2=i<6?jx+60:jx-60;fill(ell(bx2+q*u*1.6,ky-Math.sin(u*3.14)*(60+h1(i)*60),6,8,0,7),C.CREAM,{seed:i,amp:.6,step:3})}}
  rings(jx+60,ky,(t-J)/1.1);rings(jx-60,ky,(t-J-.6)/1.4,3,210);rings(x+262,y+66,((t*.55)%1),2,90);
  // a leaf lands
  const lu=(t-3.5)/1.2;if(lu>0&&lu<1)at(1030-lu*70+Math.sin(lu*9)*34,420+lu*470,1,()=>fill([[-16,0,1],[0,-9],[18,0,1],[0,8]],C.HOT,{seed:1,amp:.7}),Math.sin(lu*9)*.9);rings(960,892,(t-4.7)/1,2,110);
  const ht=t-2.75;if(ht<0)heron(1716,640,.92,t,{dip:pulse(t,.9,1.0)+pulse(t,2.0,.3)*.2});else heron(1716-ht*330,610-ht*150-Math.sin(ht*2)*20,.92,t,{fly:1});
  const ct=io((t-J-.02)/.25)-io((t-J-1.3)/.4);at(x,y+34,1.4,()=>boat(t,{cat:{crouch:.16+.3*io((t-.7)/.6)-.3*io((t-J)/.15)+.16*io((t-J-1.3)/.4),hy:20*io((t-.7)/.6)*(1-io((t-J)/.15))-8*ct,hx:12*io((t-.7)/.6),head:{fx:.6,fy:lerp(.75,-.55,ct),gy:lerp(.6,-.7,ct),pupil:lerp(.5,1,ct),earL:ct*.25+pulse(t,.5,.22)*-.8,earR:ct*-.2+pulse(t,1.3,.22)*.8,blink:pulse(t,1.15,.22)*1.2+pulse(t,3.9,.5)*1.3}}}),Math.sin(t*1.6)*.01)});
  // near pine and bank
  cam(955+t*26,560,1.05+t*.016,()=>{const sw=Math.sin(t*1.5)*6;shape([[-260,960],[40,900],[330,930],[560,1000],[700,1220,1],[-260,1220,1]],C.DARK,{seed:95,ink:0,rim:[C.SAGE,14,[.5,-.8]],in:()=>scrib(-200,900,900,320,1.4,C.NIGHT,{seed:96,gap:24,d:.3})});
   tree(-210,1010,1.5,84,TR.lean[1],TR.lean[0],{col:C.DARK,mid:C.NIGHT,lit:C.SAGE,sway:sw,tw:56,tc:C.INK,tl:C.OLV,nl:20});
   [[40,70,520,150],[420,40,420,120],[-60,210,360,130],[1900,60,360,120]].forEach((p,i)=>pad(p[0],p[1],p[2],p[3],400+i,{col:C.INK,lit:C.OLV,mid:C.DARK,nl:32,sway:sw,ld:.5,dn:340}))})}
// ---------- 8 the gardener ----------
function S_pine(t,T){const sn=[.75,1.55,2.35,3.15],cyc=sn.map(a=>clamp(1-Math.abs(t-a)/.17)).reduce((a,b)=>Math.max(a,b),0),open=.34*(1-cyc)+.02,mv=[0,54,-26,30,0],reach=Math.sin(t*1.9)*7,sl=(()=>{let v=mv[0];sn.forEach((a,i)=>{v=lerp(v,mv[i+1],io((t-a-.16)/.38))});return v})();
  cam(960,540-t*5,1.03+t*.013,()=>{sky('#c9a945','#f7e7b6',0,700);fill(ell(420,330,176,176,0,22),'#fdf4dc',{seed:2,amp:1});
  clouds(t,[[640,150,1300,150,C.CLOUD,24,7],[1500,470,1100,110,'#c6c560',28,14],[180,430,760,90,C.CLOUD,30,21],[1750,110,900,120,C.CLOUD,20,28]],-.24);
  const M=fill([[-200,1200,1],[-200,760,1],[200,700],[600,660],[1000,720],[1500,690],[2200,770,1],[2200,1200,1]],C.SAGE,{seed:4,amp:5});clip(M,()=>{woods(-120,690,2240,460,150,5,[C.OLV,C.GOLD],1.7);rim(M,C.CREAM,10,[-.5,-.8],{seed:8})});
  const sw=Math.sin(t*1.6)*7+Math.sin(t*4.3)*3;
  // tree
  limb([[1660,1240],[1600,980],[1690,760],[1560,520],[1420,350],[1250,250]],120,44,C.RUST,{seed:6,kn:.3,ink:6,amp:5,rim:[C.GOLD,20,[-.9,-.3]],in:Q=>{scrib(1200,200,620,1060,1.2,C.INK,{seed:7,gap:26,d:.3,run:40})}});
  limb([[1620,830],[1420,760],[1240,740],[1080,760]],50,20,C.RUST,{seed:8,kn:.3,ink:5,amp:4,rim:[C.GOLD,9,[-.3,-1]]});limb([[1520,470],[1700,360],[1880,320]],44,20,C.RUST,{seed:9,kn:.3,ink:5,amp:4});
  [[1840,330,460,130],[1300,250,520,150],[1720,180,420,120],[1760,640,420,130]].forEach((p,i)=>pad(p[0],p[1],p[2],p[3],500+i,{col:C.MOSS,mid:C.NIGHT,dk:C.DARK,lit:C.SAGE,nl:42,sway:sw,ld:-.4,dn:250}));
  // ladder
  limb([[340,1240],[520,640]],26,22,C.SAGE,{seed:20,ink:5,rim:[C.AMBER,7,[-1,0]]});limb([[640,1240],[560,640]],26,22,C.OLV,{seed:21,ink:5});for(let i=0;i<4;i++)limb([[396+i*40+10,1120-i*132],[626-i*18,1120-i*132]],20,20,C.SAGE,{seed:22+i,ink:4.6});
  // gardener, facing right
  const bx=600,by=560;
  limb([[bx-30,by+260],[bx+70,by+360],[bx-20,by+560],[bx-30,by+760]],150,90,C.NIGHT,{seed:30,ink:6,rim:[C.SAGE,16,[-1,0]]});
  const B=shape([[bx-130,by+330,1],[bx-152,by+160],[bx-124,by+10],[bx-50,by-66],[bx+40,by-70],[bx+112,by-10],[bx+120,by+120],[bx+92,by+330,1]],C.SEA2,{seed:31,ink:6,rim:[C.AMBER,26,[-.95,-.3]],in:()=>{fill([[bx+20,by-90,1],[bx+30,by+60],[bx-20,by+200],[bx+10,by+350,1],[bx+200,by+350,1],[bx+200,by-90,1]],C.SEA,{seed:32,amp:4});fill([[bx-20,by-80,1],[bx+30,by-60],[bx+66,by+60],[bx+70,by+300,1],[bx+44,by+300,1],[bx+38,by+80],[bx+4,by-30]],C.DARK,{seed:33,amp:1.4});ink([[bx-50,by+10],[bx-70,by+120],[bx-40,by+250]],4.4,{seed:34})}});
  fill(box(bx-140,by+286,240,44),C.HOTD,{seed:35,amp:2});ink([[bx-140,by+288],[bx+98,by+284]],5,{seed:36});
  // far arm holds the branch
  limb([[bx+70,by+10],[bx+230,by+90],[bx+390,by+130+reach]],74,48,C.SEA,{seed:37,ink:5.4});shape(ell(bx+420,by+138+reach,38,30,.2,9),C.RUST,{seed:38,ink:4.6,amp:1});
  // neck + head
  fill([[bx-52,by-44,1],[bx-34,by-96],[bx-34,by-150,1],[bx+34,by-140,1],[bx+28,by-90],[bx+44,by-40,1]],C.RUST,{seed:39,amp:1});ink([[bx+30,by-112],[bx+28,by-84],[bx+42,by-48]],4,{seed:139});shape([[bx-66,by-62],[bx-10,by-80],[bx+52,by-66],[bx+64,by-34],[bx-4,by-40],[bx-70,by-28]],C.DARK,{seed:138,ink:4,rim:[C.SAGE,7,[-.6,-.8]]});
  const nodd=Math.sin(t*1.9+.6)*.02+sl*.0009+cyc*.02;at(bx+6,by-150,1.02,()=>at(0,-61,1,()=>{const F=[[62,-70,1],[72,-44],[68,-22],[80,0],[98,20],[92,32],[78,36],[80,48],[88,55],[80,62],[85,72],[75,80],[76,98],[58,112],[16,104],[-26,80],[-48,34],[-52,-60,1]];
    shape(F,C.SKIN,{seed:40,amp:1,ink:0,in:()=>{fill([[10,-90,1],[24,-20],[34,20],[24,60],[40,120],[120,130,1],[120,-90,1]],C.RUST,{seed:41,amp:2});fill([[-80,86,1],[-20,70],[30,100],[40,130,1],[-80,130,1]],C.RUST,{seed:42,amp:2})}});
    ink([[72,-44],[68,-22],[80,0],[98,20],[92,32],[78,36]],4.6,{seed:43});ink([[78,36],[80,48],[88,55],[79,62],[85,72],[75,80],[76,98],[58,112],[14,104],[-24,80]],4.6,{seed:44,t1:.15});ink([[82,62],[66,63],[55,56]],3.8,{seed:45,t1:.1});
    ink([[36,6],[50,0],[64,4]],5.4,{seed:46,t0:.2});ink([[32,-14],[52,-22],[70,-14]],6,{seed:47,col:C.INK});ink([[26,10],[18,16]],2.8,{seed:48});ink([[28,4],[18,4]],2.8,{seed:49});ink([[62,40],[56,54]],3,{seed:50});
    fill([[-54,-20],[-30,-10],[-16,10],[-20,36],[-44,40],[-58,20]],C.CREAM,{seed:51,amp:2});dry([[-50,-14],[-40,10],[-44,34]],18,C.SAGE,{seed:52,d:.5});shape(ell(-18,24,13,20,-.1,9),C.SKIN,{seed:53,ink:3.6,amp:.6});
    // head towel
    shape([[-66,-16],[-74,-70],[-42,-118],[14,-130],[62,-108],[82,-62],[74,-34],[10,-30],[-40,-18]],C.HOT,{seed:54,ink:5,rim:['#dfe77c',18,[-.7,-.7]],in:()=>{fill([[30,-140,1],[20,-90],[40,-20,1],[120,-20,1],[120,-140,1]],C.HOTD,{seed:55});ink([[-64,-40],[0,-58],[76,-56]],4,{seed:56});for(let i=0;i<6;i++)fill(ell(-44+i*20,-84-(i%2)*14,4.5,4.5,0,6),C.HOTD,{seed:57+i,amp:.5})}});
    limb([[-64,-28],[-96,-14+sw],[-128,-20+sw*1.6]],20,30,C.HOT,{seed:63,ink:4.4,flat:true});limb([[-64,-26],[-86,10+sw],[-104+sw,34+sw*1.6]],18,26,C.HOTD,{seed:64,ink:4.4,flat:true});if(pulse(t,1.85,.22)>.5||pulse(t,.35,.2)>.5)fill([[30,-4],[50,-9],[68,-2],[66,10],[36,12]],C.RUST,{seed:65,amp:.5})}),nodd);
  // branch pad being clipped
  pad(1180,770,620,170,510,{col:C.NIGHT,mid:C.DARK,dk:C.INK,lit:C.SAGE,nl:46,sway:sw*.6,ld:-.5,dn:230});
  for(let i=0;i<9;i++){const a=-1.9+i*.1,x=930+i*46,y=640+Math.pow(i-4,2)*3-h1(i)*18;if(sn[i%4]<t&&i%2)continue;for(let k=-3;k<=3;k++)dash(x+k*5,y-26,64,4,k%2?C.SAGE:C.HOTD,-Math.PI/2+k*.17)}
  // near arm + shears
  const hx=bx+300+sl,hy=by+2+reach-cyc*5-Math.abs(sl)*.12;
  limb([[bx-40,by+10],[bx+70,by+110],[bx+190,by+66],[hx-26,hy+6]],104,58,C.SEA2,{seed:70,ink:6,open:true,in:()=>dry([[bx-40,by+60],[bx+80,by+150],[bx+220,by+100]],46,C.SEA,{seed:71,d:.8})});
  at(hx+14,hy,1,()=>{for(const s of[-1,1])at(44,0,1,()=>{fill([[-10,-6],[40,-9],[150,-1],[152,3],[40,9],[-10,7]],s<0?C.CREAM:C.AMBER,{seed:72+s,amp:.5});outline(smooth([[-10,-6],[40,-9],[150,-1],[152,3],[40,9],[-10,7]]),3.4,{seed:73+s});ink([[-6,0],[-40,s*13],[-74,s*26],[-96,s*12],[-60,s*4]],8,{seed:75+s,col:C.INK})},s*open);fill(ell(44,0,7,7,0,7),C.INK,{seed:78,amp:.4});
    shape([[-54,-30],[-16,-38],[18,-26],[26,-6],[16,8],[22,20],[6,32],[-22,38],[-56,26]],C.SKIN,{seed:79,ink:5,amp:1,rim:[C.AMBER,9,[-.3,-1]]});ink([[-12,-4],[18,-5]],3.6,{seed:80});ink([[-14,14],[18,14]],3.6,{seed:81})},.1);
  // the cat on the low bough, batting at what falls
  const bat=pulse(t,1.02,.4)+pulse(t,1.86,.4),hit=t>2.92&&t<3.34,shk=t>3.3&&t<3.85?Math.sin((t-3.3)*34)*.26:0;
  at(1452,744+Math.sin(t*1.6)*3,.98,()=>catBranch({t,paw:[lerp(-96,-176,bat),lerp(44,-34,bat)],hr:shk,hy:bat*-4,head:{fx:lerp(-.62,-.3,io((t-2.7)/.2)),fy:lerp(.45,lerp(-.3,.5,hit?1:0),io((t-2.5)/.3)),gx:hit?0:-.6+Math.sin(t*3)*.5,gy:hit?.9:.2,pupil:t<3.3?.8:.35,blink:(shk?1:0)+pulse(t,.62,.22)*1.2+pulse(t,3.86,.3)*1.3,earL:pulses(t,sn,.24)*-.5+shk,earR:pulses(t,[.95,2.2],.24)*.7-shk,whisk:shk*4}}));
  {const q=(t-2.38)/.55;const sp=(X,Y,r)=>at(X,Y,1,()=>{for(let k=-3;k<=3;k++)dash(k*6,-16,50,4.6,k%2?C.HOT:C.SAGE,-Math.PI/2+k*.2)},r);if(q>0&&q<1)sp(lerp(1120,1296,q),lerp(650,566,q)-Math.sin(q*3.1)*150,q*7);else if(hit||(t>=2.92&&t<3.34))sp(1302,568,-.35);else if(t>=3.34&&t<4.1){const u=t-3.34;sp(1302-u*150,560-u*120+u*u*900,-.35-u*9)}}
  // falling needles
  for(let k=0;k<sn.length;k++)for(let i=0;i<9;i++){const a=t-sn[k]-i*.012;if(a<0||a>2)continue;const x=1060+h1(k*9+i)*120+vn(i+k,3)*60*a+a*-20,y=640+a*40+a*a*330;dash(x,y,40,4.4,i%3?C.OLV:C.HOT,h1(i+k*5)*3+a*(h1(i)*8-4))}
  });
  cam(960-t*10,540,1.04+t*.02,()=>{const sw=Math.sin(t*1.6)*7;[[1820,1110,760,200],[1180,1190,620,150]].forEach((p,i)=>pad(p[0],p[1],p[2],p[3],520+i,{col:C.INK,mid:C.DARK,dk:C.INK,lit:C.OLV,nl:56,sway:sw,ld:-.4,dn:420}))})}
// ---------- 9 tea ----------
function S_tea(t,T){const u=eo((t-.25)/1.1),li=io((t-1.2)/1.2);cam(960,560-li*14,1.05+t*.02,()=>{bg(C.SAGE);
  at(960,540,1,()=>{for(let i=-22;i<22;i++)ink([[-1400,i*26],[0,i*26+3],[1400,i*26]],2.4,{seed:i+50,col:C.OLV,j:.6});limb([[-1400,-330],[1400,-330]],64,64,C.NIGHT,{seed:1,ink:5});scrib(-1300,-360,2600,60,0,C.MOSS,{seed:2,gap:9,d:.4})},-.12);
  // evening light through the lattice
  const d=t*6;at(960+d,540,1,()=>{const g='#c5b257';fill(corners([[-1500,-330],[300,-900],[1500,-900],[1500,300],[-500,980],[-1500,980]]),g,{seed:3,amp:7});for(let i=0;i<7;i++)limb([[-1300+i*400,-900],[-1900+i*400,1100]],40,40,C.SAGE,{seed:4+i,ink:0,amp:5});for(let i=0;i<4;i++)limb([[-1700,-140+i*330],[1700,-640+i*330]],30,30,C.SAGE,{seed:14+i,ink:0,amp:5});for(let i=-22;i<26;i++)ink([[-1400,i*26+90],[1400,i*26-200]],1.8,{seed:i+90,col:C.SAGE,j:.6})});
  // pine shadow stirring across the mats
  for(let k=0;k<5;k++){const sx=250+k*120+Math.sin(t*1.9+k*.6)*16,sy=70+k*34+Math.sin(t*2.3+k)*9;ctx.globalAlpha=.75;fill(ell(sx,sy,120-k*9,26,-.25,10),C.SAGE,{seed:20+k,amp:7});for(let i=0;i<12;i++)dash(sx-90+i*17,sy-20,54,6,C.SAGE,-1.2+i*.07+Math.sin(t*3+i)*.05);ctx.globalAlpha=1}
  // tray
  fill(ell(945,690,650,330,0,18),C.NIGHT,{seed:30,amp:5});shape(ell(960,650,640,322,0,20),C.DARK,{seed:31,ink:6,rim:[C.GOLD,13,[.5,.8]],in:()=>{fill(ell(960,634,596,288,0,20),C.INK,{seed:32,amp:2});dry(arc(960,650,560,262,-.4,.9,10),40,C.MOSS,{seed:33,d:.4});dry(arc(960,650,500,232,2.6,3.7,10),30,C.NIGHT,{seed:34,d:.6})}});
  // sweet
  const TP=[1.5,1.86],tap=Math.max(pulse(t,TP[0]-.1,.24),pulse(t,TP[1]-.1,.24)),wb=TP.reduce((m,a)=>m+(t>a?Math.exp(-(t-a)*7)*Math.sin((t-a)*34):0),0),sd=14*io((t-TP[0])/.15)+16*io((t-TP[1])/.15)+30*io((t-2.25)/.4);
  at(1386+sd,690-sd*.1,1,()=>{fill(ell(-14,26,132,62),C.INK,{seed:40,amp:2});shape(ell(0,0,130,64,0,16),C.CREAM,{seed:41,ink:5,in:()=>fill(ell(-34,18,130,58),C.AMBER,{seed:42})});const P=[];for(let i=0;i<20;i++){const a=i/20*TAU,r=i%4<2?1:.84;P.push([Math.cos(a)*62*r,-22+Math.sin(a)*44*r])}at(0,20,[1+wb*.11,1-wb*.17],()=>at(0,-20,1,()=>{shape(P,C.HOT,{seed:43,ink:4.6,rim:['#e3ea85',13,[.6,-.7]],in:()=>{fill([[-80,-10,1],[0,4],[80,6,1],[80,50,1],[-80,50,1]],C.HOTD,{seed:44});for(let i=0;i<5;i++){const a=i/5*TAU+.3;ink([[0,-26],[Math.cos(a)*50,-22+Math.sin(a)*34]],3,{seed:45+i})}}});fill(ell(0,-28,10,7,0,7),C.AMBER,{seed:51,amp:.6})}),wb*.06);limb([[74,26],[150,-44]],8,4,C.RUST,{seed:52,ink:2.6})});
  // bowl, lifted by two hands
  const by=600-li*52,bs=1+li*.07;fill(ell(850-li*16,700+li*12,250-li*20,100-li*12),C.INK,{seed:60,amp:3});
  at(860,by,bs,()=>{
    shape([[-250,-44],[-244,40],[-204,140],[-130,196],[0,212],[130,196],[204,140],[244,40],[250,-44]],C.OLV,{seed:61,ink:6.5,rim:[C.AMBER,40,[.95,.1]],in:()=>{fill([[-300,-60,1],[-20,-40],[-40,120],[20,240,1],[-300,240,1]],C.MOSS,{seed:62,amp:5});fill([[-260,70],[-120,118],[0,92],[120,134],[260,84],[260,120],[120,168],[0,126],[-120,150],[-260,106]],C.CREAM,{seed:63,amp:4});dry([[-226,10],[-200,110],[-120,178]],60,C.NIGHT,{seed:64,d:.45,run:90});ink([[150,-10],[160,70],[130,150]],8,{seed:65,col:C.AMBER,t0:.05,t1:.05})}});
    shape(ell(0,-50,252,112,0,18),C.NIGHT,{seed:66,ink:6.5,rim:[C.GOLD,13,[.3,-1]]});const sl=Math.sin(t*8.2)*Math.exp(-Math.max(0,t-1.1)*1.1)*(t>.95?1:0)+Math.sin(t*3)*.15,R=sl*3;const Q=shape(ell(0,-36+R,214,86+sl*5,sl*.035,18),C.MATCHA,{seed:67,ink:4,in:()=>{fill(ell(-60,-60,200,60),'#7c8a2c',{seed:68,amp:4});
      for(let i=0;i<42;i++){const a=h1(i)*TAU+t*.12,r=Math.sqrt(h1(i+50));const x=Math.cos(a)*r*196,y=-36+Math.sin(a)*r*76;outline(smooth(ell(x,y,4+h1(i+9)*10,2.5+h1(i+9)*5,0,7)),1.8,{seed:i,col:'#dbe07c',k:1})}
      for(let i=0;i<2;i++){const u=(t-1.02-i*.3)/1.1;if(u>0&&u<1)outline(smooth(ell(0,-36,30+u*190,(30+u*190)*.4,0,14)),4*(1-u)+.6,{seed:i+300,col:'#dbe07c',k:3})}dry(arc(sl*10,-36,180,66,3.4,5.6,10),14,'#dbe07c',{seed:69,d:.6});fill(ell(104,-22,40,13,.1,10),C.CREAM,{seed:70,amp:2})}});
    // hands
    const hand=s=>{const o=(1-u)*430;at(s*o,(1-u)*160,[s,1],()=>{
      limb([[470,420],[372,262],[282,120]],150,104,C.CREAM,{seed:80+s,ink:6,rim:[C.AMBER,22,[1,-.2]],in:()=>fill([[240,150,1],[300,190,1],[330,300,1],[372,330,1],[440,470,1],[330,470,1],[240,270,1]],'#c9c48f',{seed:81+s,amp:1})});
      shape([[330,150],[296,40],[262,-30],[236,-66],[214,-74],[204,-58],[214,-20],[214,40],[190,120],[230,190]],s>0?C.SKIN:C.RUST,{seed:82+s,ink:5.6,amp:1.3,rim:[C.AMBER,s>0?11:5,[1,-.4]]});
      for(let i=0;i<4;i++){const y=34+i*40,l=i==0?118:i==3?104:134;limb([[262,y+34],[262-l*.45,y+22],[262-l,y+6-i*2]],43,31,s>0?(i%2?C.SKIN:'#c98552'):C.RUST,{seed:84+i+s*3,ink:5,amp:1});const nx=262-l+7;fill(ell(nx,y+4-i*2,9,11,0,8),s>0?'#e0a878':'#9a5d3f',{seed:90+i,amp:.5})}})};
    hand(-1);hand(1);
    // steam
    for(let k=0;k<3;k++){const x=-90+k*90,P=[];for(let i=0;i<7;i++){const v=i/6;P.push([x+Math.sin(v*5+t*2.3+k*2)*(10+34*v),-80-v*300-k*16])}ctx.globalAlpha=.55;inkQ(smooth(P,false),11,{seed:100+k,col:C.CREAM,t0:.05,t1:.02,tl:150});ctx.globalAlpha=1}
  })});
  // a black paw, very quietly
  {const TP=[1.5,1.86],tap=Math.max(pulse(t,TP[0]-.1,.24),pulse(t,TP[1]-.1,.24)),sd=14*io((t-TP[0])/.15)+16*io((t-TP[1])/.15)+30*io((t-2.25)/.4),inn=io((t-.95)/.45),out=io((t-2.45)/.35);const px=lerp(lerp(2150,1590,inn),2150,out)-tap*62+sd*(1-out),py=lerp(lerp(470,566,inn),470,out)+tap*72;cam(960,560,1.05,()=>{fill(ell(px+40,py+70,110,34,-.2),'rgba(17,19,10,.35)',{seed:730,amp:4});at(px,py,1.06,()=>catPaw(t,-.42,760,{spread:inn*.6+tap}))})}}
// ---------- 10 from inside the tea house ----------
function S_pull(t,T){const z=lerp(1.34,1,eo(t/T*1.05)),ex=ei((t-(T-.62))/.62);cam(960,540,z,()=>{
  const gz=lerp(.9,.8,eo(t/T));ctx.save();trace(box(330,150,1260,640).map(p=>p));ctx.clip();at(960,470,gz,()=>at(-1000,-480,1,()=>{garden(t);bridge(930,676,640,206);tree(1480,662,.86,82,TR.small[1],TR.small[0],{col:C.NIGHT,mid:C.MOSS,lit:C.GOLD});tree(420,700,.96,85,TR.big[1],TR.big[0],{col:C.NIGHT,mid:C.MOSS,lit:C.SAGE});at(1262-t*30,808+Math.sin(t*2)*3,.56,()=>boat(t));const gt=t*210;for(let i=0;i<3;i++)gull(500+gt-i*80,250+i*34-gt*.1,.7,t+i*.4,-.1)}));ctx.restore();
  // dark room around the view
  const D=(x,y,w,h,s,c)=>fill(box(x,y,w,h),c||C.INK,{seed:s,amp:2});D(-400,-400,2720,560,1);D(-400,-400,740,1700,2);D(1580,-400,800,1700,3);
  for(let i=0;i<4;i++)dry([[-200,10+i*38],[960,16+i*38],[2100,8+i*38]],14,C.NIGHT,{seed:4+i,d:.4,run:220});D(-400,150,2720,13,9,C.OLV);
  fill(corners([[-400,786],[2320,786],[2320,1400],[-400,1400]]),C.DARK,{seed:10,amp:1});fill(corners([[340,788],[1580,788],[1900,1300],[20,1300]]),C.NIGHT,{seed:11,amp:4});fill(corners([[900,788],[1560,788],[1700,1000],[700,1000]]),C.OLV,{seed:12,amp:7});dry([[760,900],[1100,890],[1640,900]],60,C.SAGE,{seed:13,d:.35,run:130});for(let i=-3;i<=3;i++)ink([[960+i*210,790],[960+i*420,1300]],5,{seed:14+i});
  D(-400,780,2720,12,22,C.SAGE);for(const x of[330,1572]){const q=fill(box(x,140,28,660),C.DARK,{seed:x,amp:1});rim(q,C.GOLD,9,[x<900?1:-1,0],{seed:x+1})}
  limb([[750,160],[750,784]],12,12,C.INK,{seed:24,ink:0});limb([[1170,160],[1170,784]],12,12,C.INK,{seed:25,ink:0});
  // wind bell under the eave
  const sg=Math.sin(t*3.6)*.2+Math.sin(t*6.1)*.07;at(1040,164,1,()=>{ink([[0,0],[0,40]],3,{seed:30});shape([[-26,64],[-22,44],[0,34],[22,44],[26,64],[20,76],[-20,76]],C.CREAM,{seed:31,ink:3.6,amp:.7,in:()=>fill(ell(6,62,14,9),C.HOT,{seed:32,amp:.6})});at(0,76,1,()=>{ink([[0,0],[0,26]],2.4,{seed:33});shape(box(-13,26,26,72),C.HOT,{seed:34,ink:3,amp:.8,in:()=>fill(box(-13,62,26,40),C.HOTD,{seed:35,amp:.8})})},sg*1.6)},sg*.5);
  // guests and, between them, the cat
  const r=[C.GOLD,12,[.5,-.75],.2],nod=Math.sin(t*1.5)*4;
  const body=(x,y,s,sd,tie,n)=>at(x,y,s,()=>{shape([[-250,420,1],[-236,120],[-190,20],[-90,-46],[0,-58],[90,-46],[186,18],[232,120],[246,420,1]],C.INK,{seed:sd,ink:0,rim:r});at(0,n,1,()=>backHead(0,-176,1.22,r,sd+1,tie),n*.006)});
  body(470,960,1.06,40,true,nod);body(1490,980,1.14,60,false,-nod*.7);
  // a round fan, beating slowly
  const fa=Math.sin(t*7.4);at(1330,1010,1,()=>{limb([[120,190],[50,110],[0,40]],58,36,C.INK,{seed:70,ink:0,rim:r});at(0,30,1,()=>{limb([[0,10],[0,-44]],13,11,C.RUST,{seed:71,ink:3});shape(ell(0,-122,82*(.72+.28*Math.abs(fa)),86,0,14),C.HOT,{seed:72,ink:4.6,rim:['#e0e880',10,[.5,-.8]],in:()=>{for(let i=-3;i<=3;i++)ink([[0,-46],[i*13,-120],[i*25,-214]],2.4,{seed:73+i,col:C.HOTD});fill(ell(10,-130,30,26),C.HOTD,{seed:80,amp:1.5})}})},fa*.3-.1)});
  const ch=pulse(t,1.05,.3);at(930,1075,1.14,()=>catBack({t,ts:-1,fx:lerp(.1,.55,io((t-1.1)/.3))-.5*io((t-2.3)/.4),tilt:-.1*io((t-1.1)/.3)+.1*io((t-2.3)/.4),hy:-6*ch,earL:ch*-.3+pulse(t,1.9,.24)*-.9,earR:ch*.35+pulse(t,1.5,.24)*.9+pulse(t,.45,.24)*.8,ta:.42,tv:2.9,rim:[C.GOLD,7,[.5,-.75],.15]}));
  // the sun grows into the closing card
  if(ex>0){const sx=960+(1480-1000)*gz,sy=470+(262-480)*gz;fill(ell(sx,sy,118*gz+ex*2300,118*gz+ex*2300,0,26),C.CARD,{seed:3,amp:3+ex*10,step:14})}
  })}
// ---------- 11 card ----------
C.CARD='#77862a';
function S_card(t,T){bg(C.CARD);clouds(t,[[300,210,1300,170,'#85943a',16,5],[1640,330,1200,150,'#85943a',20,12],[960,960,1700,190,'#6c7a25',14,19]],-.2);const txt=(s,x,y,font,al,a)=>{if(a<=0)return;ctx.save();ctx.globalAlpha=a;ctx.font=font;ctx.textAlign=al;ctx.fillStyle=C.CREAM;ctx.fillText(s,x,y);ctx.restore()};
  // the sun comes up behind the sea line; the cat walks out of the island and stops in front of it
  const cx=960,hy=448,r=eo((t-.1)/.8),w=eo((t+.22)/.7);ctx.save();ctx.beginPath();ctx.rect(0,0,W,hy);ctx.clip();if(r>0)fill(ell(cx,hy+lerp(190,-34,r),158,158,0,18),C.CREAM,{seed:3,amp:2.2});ctx.restore();
  const tq=Math.floor(t*12)/12,q=clamp((tq-.35)/1.7),d=290*(q<.7?q*1.2:.84+.16*eo((q-.7)/.3)),s=.62,g=1-io((tq-1.7)/.3),x=cx-312+d,up=io((tq-2.05)/.35);
  ctx.save();ctx.beginPath();ctx.rect(0,0,W,hy+4);ctx.clip();island(cx-420,hy+2,330,138*w,11,C.DARK,{pw:1.2,amp:1.4});island(cx+400,hy+2,260,64*w,14,C.DARK,{sk:.8,amp:1.4});ctx.restore();
  at(x,hy+3,s,()=>catSide({t:tq,p:d/(CAT_STEP*s),g,wind:.2,rim:[C.HOT,5,[.85,-.45],.2],ta:lerp(-2.95,-2.2,io((tq-.9)/.8)),tc:lerp(.1,.22,io((tq-.9)/.8)),tw:.2,tv:3,head:{fx:lerp(.6,.05,up),fy:0,blink:pulse(tq,2.75,.5)*1.35+pulse(tq,4.3,.25)*1.3,pupil:.7,earL:pulse(tq,3.5,.25)*-.9,earR:pulse(tq,2.3,.25)*.8}}));
  if(w>0){const z=Math.sin(tq*2.2)*10;ink([[cx-610*w,hy+7],[cx,hy+5],[cx+590*w,hy+7]],8,{seed:5,col:C.CREAM,t0:.05,t1:.05});ink([[cx-170*w+z,hy+32],[cx+30+z,hy+31],[cx+190*w+z,hy+32]],6,{seed:6,col:C.CREAM,t0:.05,t1:.05});ink([[cx-60*w-z,hy+54],[cx+96*w-z,hy+54]],5,{seed:7,col:C.CREAM,t0:.05,t1:.05})}
  const a=io((t-.45)/.35),b=io((t-2.05)/.4);txt('Kagawa, Japan',960,660,'700 124px BG','center',a);txt('Where art comes ashore.',960,760,'500 58px BG','center',b);txt('香川',960,892,'50px YJ','center',b*.95)}
