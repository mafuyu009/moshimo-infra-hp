// ---------- the black cat: charcoal coat, gold slit eyes, tall ears, heavy tail ----------
C.CAT='#2e2b21';C.CATD='#1d1b14';C.CATL='#4f4936';C.CATI='#0c0b07';C.EYE='#ecc056';C.EYED='#b98430';C.EARIN='#6e5241';
const RL=[C.GOLD,8,[.85,-.45],.12];
function ik(ax,ay,bx,by,l1,l2,s){let dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy)||1;const m=(l1+l2)*.995;if(d>m){dx*=m/d;dy*=m/d;d=m}const a=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-a*a));return[ax+dx/d*a-dy/d*h*s,ay+dy/d*a+dx/d*h*s]}
const pulse=(t,a,d=.3)=>{const u=(t-a)/d;return u<=0||u>=1?0:Math.sin(u*Math.PI)};
const pulses=(t,A,d)=>A.reduce((m,a)=>Math.max(m,pulse(t,a,d)),0);
function tailPts(x,y,a0,c,t,o={}){const P=[[x,y]],n=o.n||7,l=o.l||30,w=o.w||3.2,A=o.a??.16;let a=a0;for(let i=1;i<=n;i++){a+=c*(o.k?o.k(i):1)+Math.sin(t*w-i*.62)*A*(i/n);x+=Math.cos(a)*l;y+=Math.sin(a)*l;P.push([x,y])}return P}
// tufts breaking the silhouette, combed along a flow direction; test picks which edge points may carry one
function tufts(Q,len,flow,o={}){const n=Q.length,N=normals(Q,true),cw=area(Q)>0?1:-1,s=o.seed||1,gap=o.gap||16;let last=-99;for(let i=0;i<n;i++){const d=N[i][2];if(d-last<gap*(.6+.8*h1(i+s)))continue;const nx=N[i][0]*cw,ny=N[i][1]*cw,p=Q[i];if(o.test&&!o.test(p[0],p[1],nx,ny))continue;last=d;
  let tx=-ny,ty=nx;const k=tx*flow[0]+ty*flow[1];if(k<0){tx=-tx;ty=-ty}const l=len*(.55+.8*h1(i*3+s)),b=len*.34;const tip=[p[0]+nx*l*.26+tx*l*.85,p[1]+ny*l*.26+ty*l*.85];
  ctx.beginPath();ctx.moveTo(p[0]-tx*b-nx*3,p[1]-ty*b-ny*3);ctx.quadraticCurveTo(p[0]+nx*l*.2+tx*l*.3,p[1]+ny*l*.2+ty*l*.3,tip[0],tip[1]);ctx.quadraticCurveTo(p[0]+tx*b*1.2,p[1]+ty*b*1.2,p[0]+tx*b*1.8-nx*3,p[1]+ty*b*1.8-ny*3);ctx.fillStyle=o.col||C.CAT;ctx.fill();
  ink([[p[0]-tx*b,p[1]-ty*b],[p[0]+nx*l*.22+tx*l*.35,p[1]+ny*l*.22+ty*l*.35],tip],o.w||3,{seed:i+s,col:C.CATI,t0:.3,t1:.05})}}
// short brush marks of lighter coat
function coat(list,flow,o={}){const s=o.seed||1;list.forEach((c,j)=>{const[x,y,rx,ry,n]=c;for(let i=0;i<n;i++){const a=h1(i*3+j*31+s)*TAU,r=Math.sqrt(h1(i*5+j*17+s)),X=x+Math.cos(a)*r*rx,Y=y+Math.sin(a)*r*ry,l=(o.l||16)*(.6+.8*h1(i+j+s)),q=vn(i*.7,s+j)*.4;ink([[X,Y],[X+(flow[0]+q*flow[1])*l*.5,Y+(flow[1]-q*flow[0])*l*.5],[X+flow[0]*l,Y+flow[1]*l]],o.w||2.4,{seed:i+j,col:o.col||C.CATL,t0:.15,t1:.05,j:.3})}})}
function catTail(P,o={}){const rm=o.rim||RL;const Q=limb(P,o.w0||30,o.w1||25,C.CAT,{seed:o.seed||401,ink:4.2,ic:C.CATI,amp:1.2,rim:rm,open:true,in:()=>dry(P.slice(1),8,C.CATL,{seed:402,d:.4,run:40})});tufts(Q,13,[P[P.length-1][0]-P[P.length-3][0],P[P.length-1][1]-P[P.length-3][1]].map((v,_,a)=>v/(Math.hypot(...a)||1)),{seed:o.seed||401,gap:26,w:2.4,test:(x,y)=>Math.hypot(x-P[0][0],y-P[0][1])>30})}
function toes(x,y,s=1){ink([[x+4*s,y-1],[x+2*s,y+7]],2.2,{seed:1,col:C.CATI});ink([[x+12*s,y-1],[x+11*s,y+6]],2.2,{seed:2,col:C.CATI})}
// head, half-width 100; fx,fy turn it
function catHead(o={}){const fx=o.fx||0,fy=o.fy||0,t=o.t||0,rm=o.rim||RL,sd=o.seed||420,wind=o.wind||0,hi=o.fur;
  const ear=(s,tw)=>{const k=1-.36*Math.max(0,s*fx),bx=s*66+fx*10;at(bx,-62+Math.abs(fy)*4,1,()=>{const fl=wind*(3+4*Math.sin(t*19+s)),X=q=>q*s*k;
      const Q=shape([[X(-44),2,1],[X(-26),-36],[X(20)-wind*12+fl,-98+fy*10,1],[X(33),-66],[X(36),-24],[X(22),34,1]],C.CAT,{seed:sd+s,ink:5,ic:C.CATI,amp:1,rim:rm});
      fill([[X(-22),0],[X(-10),-34],[X(18)-wind*11+fl,-78+fy*8,1],[X(25),-50],[X(24),8]],s*fx>.3?'#4a3a2c':C.EARIN,{seed:sd+4+s,amp:.9});fill([[X(-22),2],[X(-10),-32],[X(4),-50],[X(0),-20],[X(-4),10]],C.CATD,{seed:sd+6+s,amp:.9});
      for(let i=0;i<5;i++)ink([[X(-20+i*6),8],[X(-15+i*7),-16-i*4],[X(-6+i*7),-34-i*3]],2.6,{seed:sd+10+i,col:i%2?C.CAT:C.CATL,t0:.3,t1:.05})},s*tw*.45+fx*.05)};
  ear(-1,o.earL||0);ear(1,o.earR||0);
  const H0=[[-97+fx*5,-34],[-78+fx*6,-70],[-40+fx*8,-90],[fx*10,-94],[42+fx*8,-90],[80+fx*6,-68],[98+fx*5,-32],[101+fx*3,4],[98-Math.max(0,fx)*12,36],[80-Math.max(0,fx)*4,62],[50+fx*14,82],[22+fx*22,93+fy*5],[-20+fx*22,93+fy*5],[-50+fx*14,82],[-80-Math.min(0,fx)*4,62],[-98-Math.min(0,fx)*12,36],[-101+fx*3,4]];
  const Q=fill(H0,C.CAT,{seed:sd,amp:1});clip(Q,()=>{
    fill([[-112,20,1],[-60,44],[-30+fx*20,66],[fx*24,80],[36+fx*20,68],[62,46],[112,18,1],[112,120,1],[-112,120,1]],C.CATD,{seed:sd+20,amp:2});
    fill([[-14+fx*26,-34],[fx*28,-58],[14+fx*26,-34],[10+fx*34,2],[fx*38,16],[-10+fx*34,2]],C.CATD,{seed:sd+22,amp:1.2});
    for(const s of[-1,1])fill(ell(s*44+fx*29,-4+fy*15,34,25,s*-.12,12),C.CATD,{seed:sd+23+s,amp:1.2});
    coat([[fx*20-30,-70,26,14,hi?16:5],[fx*20+30,-70,26,14,hi?16:5]],[0,-1],{seed:sd,l:hi?15:12,w:hi?1.7:2.4});coat([[-74+fx*10,30,20,20,hi?18:5]],[-.75,.65],{seed:sd+2,l:hi?15:13,w:hi?1.7:2.4});coat([[74+fx*10,30,20,20,hi?18:5]],[.75,.65],{seed:sd+3,l:hi?15:13,w:hi?1.7:2.4});
    if(hi){coat([[fx*34,-20,9,22,10]],[0,-1],{seed:sd+5,l:10,w:1.5});coat([[-52+fx*26,-38,24,7,12]],[-.5,-.85],{seed:sd+6,l:10,w:1.4});coat([[52+fx*26,-38,24,7,12]],[.5,-.85],{seed:sd+7,l:10,w:1.4});coat([[fx*40-24,48,14,10,9]],[-.8,.5],{seed:sd+8,l:9,w:1.3});coat([[fx*40+24,48,14,10,9]],[.8,.5],{seed:sd+9,l:9,w:1.3})}});
  rim(Q,rm[0],rm[1],rm[2],{seed:sd+3,th:rm[3]});outline(Q,5,{seed:sd+2,col:C.CATI});
  const cheek=Math.sin(t*15)*3*wind;tufts(Q,20+cheek,[0,1],{seed:sd,gap:15,w:3,test:(x,y,nx)=>Math.abs(nx)>.55&&y>2&&y<66});
  // eyes
  const bl=clamp(o.blink||0),pu=o.pupil??.3,gx=o.gx||0,gy=o.gy||0;
  for(const s of[-1,1]){const k=1-.34*Math.max(0,s*fx),ex=s*45+fx*(s*fx>0?24:33),ey=-4+fy*15,w=24*k,h=18;at(ex,ey,1,()=>{
    if(bl>.85){ink([[-w-2,s*-3],[-w*.1,7],[w+2,s*3-1]],4.4,{seed:sd+50+s,col:C.CATI,t0:.3,t1:.3});ink([[-w,s*-3+5],[0,12],[w,s*3+4]],1.8,{seed:sd+51+s,col:C.CATL});return}
    const E=[[-w,s>0?8:-4],[-w*.5,-h*.72],[w*.28*s,-h*.95],[w*.62,-h*.74],[w,s>0?-4:8],[w*.45,h*.72],[-w*.4,h*.74]];
    const q=fill(E,C.EYE,{seed:sd+52+s,amp:.3,step:2.5});clip(q,()=>{fill([[-w*1.2,-h*1.3,1],[w*1.2,-h*1.3,1],[w*1.1,-h*.1],[0,-h*.32],[-w*1.1,-h*.05]],C.EYED,{seed:sd+54,amp:.5});fill(ell(0,h*.95,w*.9,h*.42),C.AMBER,{seed:sd+55,amp:.4});
      fill(ell(fx*5+gx*8*k,gy*4,lerp(2.6,12.5,pu)*k,lerp(17,16,pu),0,12),C.CATI,{seed:sd+56,amp:.2,step:2});fill(ell(fx*5+gx*8*k+5*k,-7+gy*4,3.4,4,0,8),C.CREAM,{seed:sd+57,amp:.1,step:1.5});
      if(bl>0)fill([[-w*1.4,-h*2,1],[w*1.4,-h*2,1],[w*1.4,lerp(-h,h*.5,bl),1],[-w*1.4,lerp(-h,h*.5,bl),1]],C.CATD,{seed:sd+58,amp:.3})});
    inkQ(smooth([[-w-4,s>0?10:-5],[-w*.5,-h*.78],[w*.28*s,-h*1.02],[w*.62,-h*.8],[w+4,s>0?-5:10]],false,2.5),6,{seed:sd+60+s,col:C.CATI,t0:.35,t1:.35});inkQ(smooth([[w,s>0?-4:8],[w*.45,h*.76],[-w*.4,h*.78],[-w,s>0?8:-4]],false,2.5),2.8,{seed:sd+62+s,col:C.CATI,t0:.3,t1:.3})})}
  // nose, mouth, whiskers
  const nx=fx*50,ny=43+fy*15;ink([[nx-9-fx*6,ny-30],[nx-8,ny-10]],2.4,{seed:sd+68,col:C.CATI,t0:.05});ink([[nx+9-fx*6,ny-30],[nx+8,ny-10]],2.4,{seed:sd+69,col:C.CATI,t0:.05});
  shape([[nx-11,ny-7],[nx,ny-9],[nx+11,ny-7],[nx+4,ny+4],[nx,ny+6],[nx-4,ny+4]],'#70573f',{seed:sd+70,ink:2.6,ic:C.CATI,amp:.3,step:2.5});const mo=o.mouth||0;
  ink([[nx,ny+6],[nx,ny+15]],3,{seed:sd+74,col:C.CATI,t0:.8});ink([[nx,ny+15],[nx-10,ny+22],[nx-21,ny+25]],3.4,{seed:sd+71,col:C.CATI,t0:.8,t1:.1});ink([[nx,ny+15],[nx+10,ny+22],[nx+21,ny+25]],3.4,{seed:sd+72,col:C.CATI,t0:.8,t1:.1});
  if(mo>0)fill(ell(nx,ny+20+mo*6,8+mo*5,4+mo*9,0,9),'#8d4b38',{seed:sd+73,amp:.4});
  const ww=o.ww||1.9;for(const s of[-1,1]){for(let i=0;i<4;i++){const y0=ny+3+i*5,l=(112-i*4-Math.max(0,s*fx)*46),q=Math.sin(t*9+i*1.4+s)*(1.4+wind*6)+(o.whisk||0)*9;ink([[nx+s*22,y0],[nx+s*(22+l*.5)-wind*8,y0-9+i*9+q*.5],[nx+s*(22+l*.95)-wind*26,y0-2+i*21+q]],ww,{seed:sd+80+i+s*5,col:C.CREAM,t0:.7,t1:.05,j:.3})}
    for(let i=0;i<3;i++)ink([[s*40+fx*28+i*s*5,-28+fy*12],[s*(42+i*9)+fx*26,-52+i*3],[s*(38+i*17)+fx*24-wind*8,-76+i*7+Math.sin(t*8+i)*wind*3]],ww*.8,{seed:sd+95+i+s*4,col:C.CREAM,t0:.5,t1:.05,j:.3})}}
// ---- sitting, three-quarter view; base on y=0, about 620 tall
function catSit(o={}){const t=o.t||0,rm=o.rim||RL,br=Math.sin(t*2.2)*3,oc={ink:5.4,ic:C.CATI};
  const w=o.tv??2.6,A=o.ta??1;const TP=[[-180,-52],[-262,-32],[-346,-46+Math.sin(t*w)*6*A],[-412,-104+Math.sin(t*w-.6)*16*A],[-448+Math.sin(t*w-1)*14*A,-184+Math.sin(t*w-1)*16*A],[-492+Math.sin(t*w-1.5)*34*A,-236+Math.sin(t*w-1.5)*18*A]];catTail(TP,{rim:rm,w0:62,w1:58});
  limb([[40,-60],[60,-28],[96,-18]],52,30,C.CATD,{seed:740,...oc});
  const far=limb([[150,-250],[146,-130],[140,-36]],96,44,C.CAT,{seed:741,...oc,open:true,rim:rm});shape([[104,-26],[132,-40],[172,-36],[186,-18],[176,-4],[140,2],[108,-4]],C.CAT,{seed:742,...oc,rim:rm,amp:1});toes(150,-16,1.3);
  const B=[[64,-440],[18,-400-br],[-48,-368-br],[-108,-322-br],[-154,-250],[-184,-172],[-198,-100],[-186,-48],[-150,-10],[-40,-4],[40,-40],[92,-120],[170,-220],[214,-290],[231,-350-br],[222,-404],[200,-450]];
  const Q=fill(B,C.CAT,{seed:743,amp:1.4});clip(Q,()=>{fill([[96,-420],[160,-380],[232,-410],[240,-330],[186,-250],[120,-170],[60,-60],[20,-120],[40,-250],[70,-340]],C.CATD,{seed:744,amp:4});coat([[-90,-270,60,70,16],[-10,-330,60,40,10]],[-.45,.9],{seed:745,l:24,w:3});coat([[170,-320,46,56,16]],[-.1,1],{seed:746,l:24,w:3})});
  rim(Q,rm[0],rm[1]*1.5,rm[2],{seed:747,th:rm[3]});outline(Q,5.4,{seed:748,col:C.CATI});tufts(Q,24,[-.5,.86],{seed:749,gap:26,w:3.4,test:(x,y)=>y<-60&&y>-420});
  // haunch
  const hq=fill([[-158,-172],[-108,-202],[-46,-192],[-14,-152],[-18,-100],[-48,-52],[-6,-30],[0,-10],[-18,2],[-74,2],[-150,-8],[-178,-60],[-178,-120]],C.CAT,{seed:750,amp:1.2});clip(hq,()=>{fill([[-190,-90,1],[-100,-70],[-40,-60],[20,-40,1],[20,20,1],[-190,20,1]],C.CATD,{seed:751,amp:3});coat([[-100,-140,54,44,16]],[.2,1],{seed:752,l:22,w:3})});inkQ(hq.slice(Math.floor(hq.length*.12),Math.floor(hq.length*.82)),5,{seed:753,col:C.CATI,t0:.1,t1:.3});toes(-34,-10,1.3);
  // near foreleg
  const L=o.lift||0;limb([[66,-270],[72,-150],[96+L*26,-40-L*50]],100,48,C.CAT,{seed:754,...oc,open:true,rim:[rm[0],rm[1]*.8,rm[2],.3],in:()=>coat([[70,-190,24,60,10]],[.1,1],{seed:755,l:24,w:3})});shape([[62,-20],[88,-40],[126,-36],[138,-14],[128,6],[92,12],[64,6]].map(p=>[p[0]+L*30,p[1]-L*54]),C.CAT,{seed:756,...oc,amp:1});toes(104+L*30,-12-L*54,1.3);
  at(160+(o.hx||0),-492-br+(o.hy||0),1.06,()=>catHead({fx:.1,...(o.head||{}),t,rim:rm.map((v,i)=>i==1?v*1.1:v)}),o.hr||0)}
// ---- side view, facing right, paws on y=0. p: step cycle, g: how much it is walking
const CAT_STEP=123;
function catSide(o={}){const t=o.t||0,p=o.p||0,g=o.g??1,st=74*g,rm=o.rim||RL,bob=k=>Math.sin(p*TAU*2+k)*3.4*g,cr=o.crouch||0,sY=-120+cr*40+bob(0),hY=-126+cr*18+bob(2.2),oc={ink:4.2,ic:C.CATI,open:true};
  const foot=(ph,bx)=>{let u=((p+ph)%1+1)%1;const D=.6;if(u<D)return[bx+lerp(.5,-.5,u/D)*st,0,0];const v=(u-D)/(1-D);return[bx+lerp(-.5,.5,io(v))*st,-Math.sin(v*Math.PI)*25*g,Math.sin(v*Math.PI)*g]};
  const paw=(F,c,sd,r)=>{at(F[0]+6,F[1]-9,1,()=>{shape([[-18,0],[-12,-12],[8,-12],[22,-4],[24,6],[10,10],[-14,10]],c,{seed:sd,ink:3.8,ic:C.CATI,amp:.5,rim:rm,step:4});ink([[8,-1],[7,7]],2,{seed:1,col:C.CATI});ink([[15,-1],[15,6]],2,{seed:2,col:C.CATI})},r)};
  const front=(ph,off,c,sd)=>{const F=foot(ph,92+off),S=[84+off*.6,sY],E=ik(S[0],S[1],F[0],F[1]-9,64,62,1);paw(F,c,sd+1,F[2]*.5);limb([[S[0],S[1]-22],E,[F[0]-3,F[1]-24],[F[0]-1,F[1]-13]],58,24,c,{seed:sd,...oc,amp:.9,rim:rm,in:()=>c==C.CAT&&coat([[E[0],E[1]-16,14,30,6]],[.05,1],{seed:sd,l:15,w:2.2})})};
  const hind=(ph,off,c,sd)=>{const F=foot(ph,-94+off),H=[-84+off*.5,hY],K=[F[0]-20-F[2]*12,F[1]-44+F[2]*4],N=ik(H[0],H[1],K[0],K[1],58,54,-1);paw(F,c,sd+2,F[2]*.6);limb([[H[0]-4,H[1]-14],[N[0]-4,N[1]-2]],92,56,c,{seed:sd,...oc,amp:1,in:()=>c==C.CAT&&coat([[H[0],H[1]+4,26,34,9]],[.2,1],{seed:sd,l:16,w:2.3})});limb([[lerp(H[0],N[0],.62),lerp(H[1],N[1],.62)],[N[0]-5,N[1]+4],K],56,31,c,{seed:sd+1,...oc,amp:.8});limb([K,[lerp(K[0],F[0]-5,.5)-2,lerp(K[1],F[1]-12,.5)],[F[0]-5,F[1]-12]],31,23,c,{seed:sd+3,...oc,amp:.6})};
  hind(.5,13,C.CATD,600);front(.75,15,C.CATD,605);
  catTail(tailPts(-112,hY-34,o.ta??-2.75,o.tc??.2,t,{a:o.tw??.17,w:o.tv??3.4,n:8,l:31}),{rim:rm,seed:610,w0:34,w1:29});
  const sb=bob(0)+cr*40,hb=bob(2.2)+cr*18,hx=150+(o.hx||0),hy=-240+sb*.6+(o.hy||0)+bob(1)*.5;
  const Q=fill([[116,-102+sb],[138,-146+sb],[lerp(146,hx+20,.6),lerp(-190+sb,hy+40,.7)],[hx-10,hy-6],[hx-50,hy+14],[74,-206+sb],[20,-194+(sb+hb)/2],[-44,-198+hb],[-98,-190+hb],[-130,-160+hb],[-128,-116+hb],[-86,-94+hb*.5],[-10,-82+(sb+hb)*.4],[60,-78+sb*.5],[98,-86+sb]],C.CAT,{seed:611,amp:1.2});
  clip(Q,()=>{fill([[-140,-112+hb,1],[-60,-116+hb],[20,-106],[90,-112+sb],[150,-120+sb,1],[150,-60,1],[-140,-60,1]],C.CATD,{seed:612,amp:3});fill([[96,hy+20],[130,hy+50],[170,hy+40],[150,-150+sb],[120,-130+sb]],C.CATD,{seed:613,amp:3});coat([[-10,-158+hb*.5,80,22,20]],[-1,.18],{seed:614,l:20,w:2.5});coat([[70,-164+sb,24,26,9]],[-.5,.86],{seed:615,l:18,w:2.5})});
  rim(Q,rm[0],rm[1],rm[2],{seed:616,th:rm[3]});outline(Q,4.4,{seed:617,col:C.CATI});tufts(Q,15,[-.9,.42],{seed:618,gap:20,w:2.6,test:(x,y)=>x<hx-44});
  hind(0,-4,C.CAT,620);front(.25,-4,C.CAT,626);
  at(hx,hy,.55,()=>catHead({fx:.55,ww:2.6,...(o.head||{}),t,rim:rm.map((v,i)=>i==1?v*1.5:v)}),o.hr||0)}
// ---- sitting, seen from behind, base on y=0
function catBack(o={}){const t=o.t||0,rm=o.rim||RL,br=Math.sin(t*2.1)*2,hx=o.hx||0,fx=o.fx||0,s=o.ts??1,hy=(o.hy||0)*.6;
  catTail(tailPts(s*58,-22,s>0?.2:Math.PI-.2,s*-.05,t,{a:o.ta??.34,w:o.tv??2.7,n:7,l:31}),{rim:rm,seed:640,w0:36,w1:31});
  const Q=fill([[-88,-4],[-106,-54],[-92,-116],[-68,-166],[-54,-206-br],[-34,-236-br+hy],[34,-236-br+hy],[54,-206-br],[68,-166],[92,-116],[106,-54],[88,-4],[0,5]],C.CAT,{seed:641,amp:1.3});
  clip(Q,()=>{fill([[-120,10,1],[-120,-60,1],[-60,-46],[0,-60],[60,-46],[120,-60,1],[120,10,1]],C.CATD,{seed:642,amp:3});coat([[0,-120,60,70,26]],[0,1],{seed:643,l:19,w:2.5});ink([[-70,-84],[-48,-44],[-58,-4]],3.4,{seed:644,col:C.CATI,t0:.1,t1:.1});ink([[70,-84],[48,-44],[58,-4]],3.4,{seed:645,col:C.CATI,t0:.1,t1:.1});ink([[0,-190],[3,-120],[0,-50]],3,{seed:646,col:C.CATD,t0:.1,t1:.1})});
  rim(Q,rm[0],rm[1],rm[2],{seed:647,th:rm[3]});outline(Q,4.6,{seed:648,col:C.CATI});tufts(Q,15,[0,1],{seed:649,gap:20,w:2.6,test:(x,y)=>y<-20&&y>-200});
  at(hx,-262-br+(o.hy||0),.6,()=>headBack(t,fx,o,rm),o.tilt||0)}
function headBack(t,fx,o,rm){const ear=(k,tw)=>at(k*60+fx*12,-56,1,()=>shape([[k*-40,18,1],[k*-22,-36],[k*20,-98+(o.fy||0)*8,1],[k*33,-60],[k*36,26,1]],C.CAT,{seed:655+k,ink:5,ic:C.CATI,amp:1,rim:rm}),k*tw*.5+fx*.08);ear(-1,o.earL||0);ear(1,o.earR||0);
  if(Math.abs(fx)>.28)for(let i=0;i<4;i++){const k=Math.sign(fx);ink([[k*90,24+i*7],[k*132,14+i*11],[k*170,16+i*18+Math.sin(t*8+i)*2]],2.6,{seed:652+i,col:C.CREAM,t0:.6,t1:.05})}
  const Q=fill([[-96,-20],[-78,-64],[-36,-88],[8,-90],[48,-84],[84,-58],[98,-14],[94+Math.max(0,fx)*20,26],[66+Math.max(0,fx)*18,62],[30,82],[-30,82],[-66+Math.min(0,fx)*18,62],[-94+Math.min(0,fx)*20,28]],C.CAT,{seed:658,amp:1});clip(Q,()=>{fill([[-120,40,1],[0,52],[120,40,1],[120,110,1],[-120,110,1]],C.CATD,{seed:659,amp:2});coat([[fx*18,-10,56,54,22]],[0,1],{seed:660,l:20,w:3.4})});rim(Q,rm[0],rm[1]*1.4,rm[2],{seed:661,th:rm[3]});outline(Q,5.4,{seed:662,col:C.CATI});tufts(Q,20,[0,1],{seed:663,gap:17,w:3.4,test:(x,y,nx)=>y>0&&Math.abs(nx)>.4})}
// ---- walking away from us, seen from behind and a little above, so all four legs read; hind paws on y=0
function catAway(o={}){const t=o.t||0,p=o.p||0,g=o.g??1,rm=o.rim||RL,s=Math.sin(p*TAU),c=Math.cos(p*TAU),sw=s*5*g,oc={ink:4.2,ic:C.CATI,open:true},SX=70;
  const leg=(x,y0,ph,tx,top,w0,w1,c0,sd,lit)=>{const q=Math.sin((p+ph)*TAU),z=Math.cos((p+ph)*TAU),l=Math.max(0,q)*26*g,dx=z*9*g,dy=-z*17*g,X=x+dx,Y=y0+dy-l;shape(ell(X+2,Y-9,17,10.5,0,9),c0,{seed:sd+1,ink:3.8,ic:C.CATI,amp:.5,rim:rm});if(l>10)fill(ell(X,Y-4,10,5,0,8),'#7a5943',{seed:sd+2,amp:.4});limb([[tx,top],[lerp(tx,X,.55)+5,lerp(top,Y,.55)-l*.3],[X,Y-16]],w0,w1,c0,{seed:sd,...oc,amp:.8,rim:lit?rm:[rm[0],3,rm[2],.45]})};
  leg(SX-28,-74,.75,SX-26+sw*.4,-180,46,24,C.CATD,664,0);leg(SX+34,-62,.25,SX+36+sw*.4,-180,50,25,C.CAT,667,1);
  const hx=SX+24+(o.hx||0)+sw*.4,hy=-274+Math.abs(c)*4*g+(o.hy||0);limb([[SX+4,-200],[hx-2,hy+26]],88,62,C.CAT,{seed:670,...oc,rim:rm});
  const Q=fill([[-62+sw,-92],[-70+sw,-142],[-50+sw,-188],[2,-218],[SX-14,-236],[SX+36,-226],[SX+60,-186],[SX+46,-142],[SX+2,-108],[40+sw,-82],[-26+sw,-72]],C.CAT,{seed:680,amp:1.1});clip(Q,()=>{fill([[SX+70,-150,1],[SX+40,-146],[SX-10,-116],[40,-66,1],[SX+70,-60,1]],C.CATD,{seed:679,amp:2});coat([[16,-160,62,40,24]],[.5,-.85],{seed:681,l:18,w:2.4})});ink([[6+sw,-172],[36,-200],[SX+2,-226]],3,{seed:685,col:C.CATD,t0:.1,t1:.1});rim(Q,rm[0],rm[1],rm[2],{seed:682,th:rm[3]});outline(Q,4.4,{seed:683,col:C.CATI});tufts(Q,14,[-.5,.85],{seed:684,gap:19,w:2.5,test:(x,y)=>y<-96&&x<30});
  at(hx,hy,.54,()=>headBack(t,o.fx??.3,o,rm),(o.fx||0)*.1);
  leg(36,-9,0,33+sw,-116,66,26,C.CAT,694,0);leg(-34,0,.5,-32+sw,-112,68,26,C.CAT,690,0);
  catTail(tailPts(-16+sw,-152,-2.25,.13,t,{a:.2,w:5,n:7,l:28}),{rim:rm,seed:698,w0:32,w1:28})}
// ---- stretched along a branch, facing left; the branch runs under y=0
function catBranch(o={}){const t=o.t||0,rm=o.rim||RL,br=Math.sin(t*2)*2,oc={ink:4.2,ic:C.CATI};
  catTail(tailPts(126,-26,.9,.12,t,{a:.3,w:2.5,n:7,l:30,k:i=>i<4?1:-1.6}),{rim:rm,seed:700,w0:34,w1:29});
  limb([[96,-30],[88,10],[70,36]],48,26,C.CATD,{seed:701,...oc,rim:rm});limb([[-80,-26],[-104,10],[-118,32]],40,25,C.CATD,{seed:706,...oc,rim:rm});
  const hx=-160+(o.hx||0),hy=-112+(o.hy||0);
  const Q=fill([[-128,-30],[-150,-66],[hx-6,hy+30],[hx+30,hy-20],[-84,-100-br],[-20,-92-br],[56,-98-br],[120,-82],[146,-38],[126,4],[40,8],[-60,8],[-112,-2]],C.CAT,{seed:702,amp:1.2});clip(Q,()=>{fill([[-160,-30,1],[-60,-22],[60,-20],[160,-30,1],[160,20,1],[-160,20,1]],C.CATD,{seed:703,amp:3});coat([[10,-64,86,20,22]],[1,.16],{seed:704,l:19,w:2.5});ink([[72,-72],[40,-36],[64,2]],3.6,{seed:705,col:C.CATI,t0:.1,t1:.1})});rim(Q,rm[0],rm[1],rm[2],{seed:707,th:rm[3]});outline(Q,4.4,{seed:708,col:C.CATI});tufts(Q,15,[.9,.3],{seed:709,gap:20,w:2.6,test:(x,y)=>x>-90&&y<-20});
  const P=o.paw||[-96,44];limb([[-74,-34],[lerp(-70,P[0],.55)+6,lerp(-30,P[1],.5)+8],P],46,26,C.CAT,{seed:711,...oc,open:true,rim:rm});shape(ell(P[0]-3,P[1]+3,18,14,.2,9),C.CAT,{seed:712,ink:3.8,ic:C.CATI,rim:rm,amp:.6});
  at(hx,hy,.57,()=>catHead({fx:-.5,fy:.5,ww:2.6,...(o.head||{}),t,rim:rm.map((v,i)=>i==1?v*1.5:v),seed:440}),o.hr||0)}
// ---- from above, nose toward +x
function catTop(t,s=1){ctx.save();ctx.scale(s,s);catTail(tailPts(-26,0,Math.PI,.0,t,{a:.5,w:4,n:6,l:9}),{w0:9,w1:8,rim:[C.GOLD,2,[0,-1]]});const S=(P,d)=>shape(P,C.CAT,{seed:d,ink:2.6,ic:C.CATI,amp:.4,rim:[C.GOLD,2.5,[0,-1]]});S(ell(-4,0,27,14,0,10),1);S([[22,-13,1],[30,-20,1],[36,-8,1]],3);S([[22,13,1],[30,20,1],[36,8,1]],4);S(ell(29,0,13.5,13,0,9),5);ctx.restore()}
// ---- foreleg reaching in, paw at 0,0, leg comes from direction a
function catPaw(t,a,l,o={}){const c=Math.cos(a),s=Math.sin(a),sp=o.spread||0,rm=o.rim||[C.GOLD,12,[.2,-1]],L=[[c*l,s*l],[c*l*.5-s*16,s*l*.5+c*16],[c*40,s*40]];
  const Q=limb(L,128,88,C.CAT,{seed:720,ink:6,ic:C.CATI,rim:rm,open:true,in:()=>{for(let k=0;k<4;k++)coat([[c*(130+k*150),s*(130+k*150)+10,70,34,12]],[-c,-s],{seed:721+k,l:34,w:3.6})}});tufts(Q,26,[-c,-s],{seed:725,gap:40,w:3.6,test:(x,y)=>Math.hypot(x,y)>90});
  shape(ell(c*14,s*14,56,48,a,12),C.CAT,{seed:722,ink:6,ic:C.CATI,rim:rm});for(let i=-1;i<=1;i++){const b=a+Math.PI+i*(.44+sp*.14);shape(ell(Math.cos(b)*36,Math.sin(b)*36,24,18,b,9),C.CAT,{seed:724+i,ink:5,ic:C.CATI,rim:[C.GOLD,5,[.2,-1]]})}fill(ell(c*16,s*16,40,36,a,10),C.CAT,{seed:729,amp:1});coat([[c*16,s*16,26,24,9]],[-c,-s],{seed:730,l:20,w:3})}
