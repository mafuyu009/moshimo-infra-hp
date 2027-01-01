// ---------- the black cat: small head in three-quarter view, long neck, two hard tones and a thin warm rim ----------
C.CAT='#3b372b';C.CATD='#17160f';C.CATI='#0b0b06';C.EYE='#f2b53c';C.EYED='#c98a24';C.EARIN='#6a5646';C.WHISK='#d9b27e';
const RL=[C.RIM,8,[.7,-.55],.1];
function ik(ax,ay,bx,by,l1,l2,s){let dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy)||1;const m=(l1+l2)*.995;if(d>m){dx*=m/d;dy*=m/d;d=m}const a=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-a*a));return[ax+dx/d*a-dy/d*h*s,ay+dy/d*a+dx/d*h*s]}
const pulse=(t,a,d=.3)=>{const u=(t-a)/d;return u<=0||u>=1?0:Math.sin(u*Math.PI)};
const pulses=(t,A,d)=>A.reduce((m,a)=>Math.max(m,pulse(t,a,d)),0);
function tailPts(x,y,a0,c,t,o={}){const P=[[x,y]],n=o.n||7,l=o.l||30,w=o.w||3.2,A=o.a??.16;let a=a0;for(let i=1;i<=n;i++){a+=c*(o.k?o.k(i):1)+Math.sin(t*w-i*.62)*A*(i/n);x+=Math.cos(a)*l;y+=Math.sin(a)*l;P.push([x,y])}return P}
const OC={ink:3.6,ic:C.CATI};
// silhouette + clipped planes + rim
function body(P,planes,rm,o={}){const Q=fill(P,o.col||C.CAT,{seed:o.seed||1,amp:1});clip(Q,()=>planes.forEach((p,i)=>fill(p[0],p[1]||C.CATD,{seed:(o.seed||1)+i+1,amp:1})));if(rm)rim(Q,rm[0],rm[1],rm[2],{th:rm[3]});if(o.ink!==0)outline(Q,o.ink||3.6,{col:C.CATI});return Q}
function catTail(P,o={}){const rm=o.rim||RL,w0=o.w0||25,w1=o.w1||21;limb(P,w0,w1,C.CAT,{seed:o.seed||401,...OC,amp:1,rim:rm,open:true,in:()=>{const Q=smooth(P,false,8),N=normals(Q,false),s=o.sd||1;const A=Q.map((p,i)=>[p[0]-N[i][0]*s*w0*.05,p[1]-N[i][1]*s*w0*.05]),B=Q.map((p,i)=>[p[0]-N[i][0]*s*w0,p[1]-N[i][1]*s*w0]);trace(A.concat(B.reverse()));ctx.fillStyle=C.CATD;ctx.fill()}})}
// head in three-quarter view, facing right. yaw: + away into profile, - toward us
function head34(o={}){const t=o.t||0,rm=o.rim||RL,wind=o.wind||0,yaw=o.yaw||0,bl=clamp((o.blink||0)),pu=.18+.82*(o.pupil??.5),gx=o.gx||0,gy=o.gy||0,k=.3;
  const m=(X,Y,c,w=1)=>{let x=X;if(x>740)x=740+(x-740)*.9;x+=yaw*22*w*clamp((X-380)/420);return[(x-560)*k,(Y-610)*k,c]},M=(L,w)=>L.map(p=>m(p[0],p[1],p[2],w));
  const tw=(L,px,py,a)=>{const c=Math.cos(a),s=Math.sin(a);return L.map(p=>[px+(p[0]-px)*c-(p[1]-py)*s,py+(p[0]-px)*s+(p[1]-py)*c,p[2]])},fl=wind*(4+5*Math.sin(t*18));
  // far ear
  {const a=(o.earR||0)*.4+fl*.006,E=L=>M(tw(L,695,410,a),-.25);body(E([[606,372,1],[690,300],[842,206,1],[836,300],[796,400],[770,468,1],[690,470,1]]),[[E([[742,392,1],[822,250,1],[820,320],[772,450,1]]),C.EARIN]],rm,{seed:300})}
  // near whiskers' far side, behind the muzzle
  const wk=(P,w=1.9)=>ink(P,w*(o.ww||1),{seed:340,col:C.WHISK,t0:.9,t1:.05,tl:200}),q=i=>Math.sin(t*8+i*1.3)*(2+wind*16)+(o.whisk||0)*26;
  for(let i=0;i<4;i++)wk([m(858,690+i*16),m(960-i*12,[688,752,812,842][i]+q(i)*.5),m([1180,1108,1050,985][i]-wind*60,[790,905,985,1010][i]+q(i))]);
  // skull
  const S=M([[196,440],[250,372],[330,330],[430,310],[530,318],[630,344],[722,398],[788,470],[815,520,1],[816,578],[850,624],[861,668],[849,724],[812,766],[802,808],[768,842],[690,862],[560,866],[430,846],[300,800],[205,720],[165,620],[166,520]]);
  body(S,[[M([[150,410,1],[320,420,1],[400,352,1],[452,352,1],[424,430,1],[330,512],[262,604,1],[250,650],[372,694],[470,738],[590,792],[716,824],[830,822,1],[830,920,1],[120,920,1]]),C.CATD],[M([[700,470,1],[770,560],[792,640,1],[748,606],[706,548]]),'#2b281f']],rm,{seed:301});
  // near ear
  {const a=(o.earL||0)*.4-fl*.006,E=L=>M(tw(L,330,420,a),.2);body(E([[196,500,1],[196,330],[232,150],[276,42],[300,36],[352,98],[424,232],[506,338,1],[430,420],[330,470]]),[[E([[240,330],[246,190],[276,92],[306,78],[352,140],[396,234],[420,318],[352,410],[286,440],[254,400]]),C.EARIN],[E([[440,372,1],[344,212,1],[384,318,1],[330,256,1],[360,372,1],[318,330,1],[330,450,1],[460,460,1]]),C.CATD]],rm,{seed:302})}
  // brow whiskers
  for(let i=0;i<2;i++)wk([m(792,476+i*14),m(846,398+i*44+q(i)*.4),m(930-wind*50,362+i*52+q(i))],1.5);
  // eyes
  const eye=(P,cx,cy,ir,w)=>{const E=M(P,w),c=m(cx,cy,0,w);if(bl>.82){const a=E[0],b=E[4],lo=E[6];ink([[a[0]+1,a[1]+4],[lerp(a[0],b[0],.45),Math.max(lo[1],E[5][1])+1],[b[0],b[1]-1]],3.8*(ir>20?1:.8),{seed:310,col:C.EYED,t0:.3,t1:.4});return}
    const Q=fill(E,C.EYE,{seed:311,amp:.15,step:2});clip(Q,()=>{const top=Math.min(...E.map(p=>p[1])),bot=Math.max(...E.map(p=>p[1])),L=E[0][0]-6,R=E[4][0]+6;fill([[L,top-4,1],[R,top-4,1],[R,lerp(top,bot,.62)],[lerp(L,R,.5),lerp(top,bot,.26)],[L,lerp(top,bot,.36)]],C.EYED,{seed:312,amp:.2});
      fill(ell(c[0]+gx*6*(ir/30),c[1]+gy*4,lerp(.1,.62,pu)*ir*k,ir*1.18*k,.08,12),C.CATI,{seed:313,amp:.1,step:1.5});fill(ell(c[0]+gx*6*(ir/30)+ir*.1,c[1]+gy*4-ir*.14,ir*.075,ir*.085,0,8),C.CREAM,{seed:314,amp:.05,step:1});
      const lid=Math.max(bl,o.lid??.08);fill([[L-6,top-20,1],[R+6,top-20,1],[R+6,lerp(top,bot,lid+.1),1],[lerp(L,R,.4),lerp(top,bot,lid*.9),],[L-6,lerp(top,bot,lid*.8),1]],C.CAT,{seed:315,amp:.1})});
    inkQ(smooth([[E[0][0]-4,E[0][1]-1],E[1],E[2],E[3],[E[4][0]+2,E[4][1]+2]],false,2),6.4*(ir>20?1:.7),{seed:316,t0:.3,t1:.5});inkQ(smooth([E[4],E[5],E[6],E[7],E[0]],false,2),2.6,{seed:317})};
  eye([[506,456,1],[548,432],[604,430],[656,464],[690,560,1],[644,566],[588,552],[538,514]],612,500,44,.55);
  clip(smooth(S,true),()=>eye([[766,550,1],[786,528],[808,524],[824,546],[822,588,1],[806,592],[786,584],[771,568]],802,557,17,.95));
  // nose and a quiet mouth
  shape(M([[782,616],[816,608],[852,626],[850,648],[828,668],[800,648]]),'#80604c',{seed:320,ink:2,ic:C.CATI,amp:.2,step:3,in:()=>fill(M([[780,606,1],[860,606,1],[850,630],[810,622],[786,640]]),'#a8836a',{seed:321,amp:.2})});
  const mo=o.mouth||0;ink(M([[828,668],[816,696],[808,722]]),2.6,{seed:322,col:C.CATI,t0:.9,t1:.9});ink(M([[852,724],[808,726],[758,744],[712,744],[676,718]]),3.2,{seed:323,col:C.CATI,t0:.7,t1:.2});if(mo>0)fill(M([[806,728],[770,742],[748,748],[770,748+46*mo],[800,748+40*mo]]),'#8d4b38',{seed:324,amp:.2});
  // near whiskers
  for(let i=0;i<4;i++)wk([m(742-i*8,662+i*16),m([500,470,490,540][i],[612,668,722,770][i]+q(i+4)*.5),m([170,210,275,360][i]-wind*70,[690,762,846,910][i]+q(i+4))])}
const H34=(x,y,s,o,flip,rot=0)=>{const a=o.fy||0;at(x,y,[flip?-s:s,s],()=>at(0,0,1,()=>head34({...o,yaw:o.yaw??((o.fx??.6)-.6)}),a*.3+rot))};
// ---- sitting: chest to the left, looking back over the shoulder to the right; base on y=0, tail hanging over the edge
function catSit(o={}){const t=o.t||0,rm=o.rim||RL,br=Math.sin(t*2)*2.4,S=(X,Y,c)=>[(X-330)*.62,(Y-930)*.62,c],M=L=>L.map(p=>S(p[0],p[1]-(p[1]<620?br*(620-p[1])/320:0),p[2])),w=o.tv??2.2,A=o.ta??1;
  const a=Math.sin(t*w),b=Math.sin(t*w-.9);catTail(M([[440,900],[535,930],[592,1010],[586,1096+a*6*A],[522+a*8*A,1152],[430+a*22*A,1152+b*10*A],[384+b*26*A,1096+b*22*A]]),{rim:rm,w0:42,w1:34,seed:401,sd:-1});
  // far foreleg
  body(M([[96,600],[170,600],[168,720],[150,836],[120,856],[78,852],[76,830],[104,806],[104,720]]),[],rm,{seed:410,col:C.CATD});
  body(M([[150,140],[112,190],[96,262],[64,336],[44,418],[58,520],[88,636],[124,740],[230,790],[420,760],[500,640],[470,532],[384,432],[314,388],[294,336],[282,260],[276,190]]),
    [[M([[150,200,1],[258,262,1],[236,312,1],[196,360],[184,470,1],[204,560],[168,680,1],[196,800,1],[110,760,1],[132,640,1],[92,520],[112,452,1],[92,404],[120,330,1]])],[M([[290,300,1],[322,420],[372,452,1],[402,520],[470,560,1],[540,800,1],[260,800,1],[286,640,1],[300,520],[284,420,1]])]],rm,{seed:411});
  // haunch
  body(M([[226,800],[238,700],[296,624],[380,574],[450,580],[500,636],[526,750],[510,860],[476,930],[380,938],[270,936],[226,900]]),[[M([[254,900,1],[246,760],[318,668,1],[346,700,1],[436,634,1],[498,760],[500,850],[462,960,1],[250,960,1]])]],rm,{seed:412});
  body(M([[214,930],[222,896],[280,880],[340,900],[352,930],[300,946],[236,946]]),[[M([[250,924,1],[360,900,1],[360,960,1],[240,960,1]])]],rm,{seed:413});
  // near foreleg, catching the light
  const L=o.lift||0;body(M([[188,420],[206,340],[250,306],[288,342],[298,440],[286,540],[256,620],[236,720],[216,812],[206,860]].concat([[196,880],[140,884],[122,864],[140,838],[166,820],[178,720],[196,600],[184,500]])),[[M([[262,300,1],[272,420],[236,470,1],[262,560],[226,640,1],[300,640,1],[310,300,1]])],[M([[186,560,1],[214,600,1],[190,720],[176,820,1],[150,820,1],[160,640,1]])]],rm,{seed:414});
  const h=S(236,186);H34(h[0]+(o.hx||0),h[1]-br+(o.hy||0),.72,{t,rim:[rm[0],rm[1]*1.3,rm[2],rm[3]],...(o.head||{})},false,o.hr||0)}
// ---- side view, facing right, paws on y=0. p: step cycle, g: how much it is walking
const CAT_STEP=123;
function catSide(o={}){const t=o.t||0,p=o.p||0,g=o.g??1,st=74*g,rm=o.rim||RL,bob=k=>Math.sin(p*TAU*2+k)*3.2*g,cr=o.crouch||0,sY=-132+cr*40+bob(0),hY=-134+cr*18+bob(2.2),oc={...OC,open:true};
  const foot=(ph,bx)=>{let u=((p+ph)%1+1)%1;const D=.6;if(u<D)return[bx+lerp(.5,-.5,u/D)*st,0,0];const v=(u-D)/(1-D);return[bx+lerp(-.5,.5,io(v))*st,-Math.sin(v*Math.PI)*24*g,Math.sin(v*Math.PI)*g]};
  const paw=(F,c,sd,r)=>at(F[0]+6,F[1]-8,1,()=>shape([[-15,-2],[-8,-11],[8,-11],[20,-4],[23,5],[10,9],[-13,9]],c,{seed:sd,ink:3,ic:C.CATI,amp:.3,rim:rm,step:4}),r);
  const front=(ph,off,c,sd)=>{const F=foot(ph,94+off),S=[86+off*.6,sY],E=ik(S[0],S[1],F[0],F[1]-9,70,66,1),near=c==C.CAT;paw(F,c,sd+1,F[2]*.5);limb([[S[0]-4,S[1]-22],E,[F[0]-3,F[1]-28],[F[0]-1,F[1]-12]],50,17,c,{seed:sd,...oc,amp:.6,rim:rm,in:()=>near&&fill([[S[0]-44,S[1]-50,1],[S[0]-12,S[1]-20,1],[E[0]-6,E[1]-6,1],[F[0]-4,F[1],1],[F[0]-60,F[1],1]],C.CATD,{seed:sd+2,amp:.6})})};
  const hind=(ph,off,c,sd)=>{const F=foot(ph,-94+off),H=[-82+off*.5,hY],K=[F[0]-21-F[2]*12,F[1]-46+F[2]*4],N=ik(H[0],H[1],K[0],K[1],60,56,-1),near=c==C.CAT;paw(F,c,sd+2,F[2]*.6);limb([[lerp(H[0],N[0],.5),lerp(H[1],N[1],.5)],[N[0]-4,N[1]+2],K],44,23,c,{seed:sd+1,...oc,amp:.5});limb([K,[lerp(K[0],F[0]-5,.5)-2,lerp(K[1],F[1]-12,.5)],[F[0]-4,F[1]-11]],23,17,c,{seed:sd+3,...oc,amp:.4,rim:rm});limb([[H[0]-4,H[1]-14],[N[0]-4,N[1]-4]],84,42,c,{seed:sd,...oc,amp:.6,in:()=>near&&fill([[H[0]-4,H[1]+4],[H[0]+20,H[1]-22],[H[0]+70,H[1]-10,1],[N[0]+50,N[1]+50,1],[N[0]-14,N[1]+40,1],[N[0]+2,N[1]-18]],C.CATD,{seed:sd+2,amp:.6})})};
  hind(.5,13,C.CATD,600);front(.75,15,C.CATD,605);
  catTail(tailPts(-110,hY-36,o.ta??-2.75,o.tc??.2,t,{a:o.tw??.17,w:o.tv??3.4,n:8,l:32}),{rim:rm,seed:610,w0:25,w1:21});
  const sb=bob(0)+cr*40,hb=bob(2.2)+cr*18,hx=142+(o.hx||0),hy=-268+sb*.6+(o.hy||0)+bob(1)*.5;
  body([[104,-112+sb],[126,-150+sb],[lerp(132,hx+14,.6),lerp(-196+sb,hy+48,.65)],[hx+18,hy+30],[hx-26,hy-14],[hx-46,hy+26],[lerp(74,hx-46,.35),-214+sb*.9],[40,-196+sb*.7],[-20,-190+(sb+hb)/2],[-84,-198+hb],[-122,-172+hb],[-128,-132+hb],[-92,-112+hb*.5],[-20,-104+(sb+hb)*.4],[50,-92+sb*.5],[86,-96+sb]],
    [[[[-140,-128+hb,1],[-70,-146+hb,1],[-10,-132],[34,-150+sb,1],[70,-126+sb,1],[104,-172+sb,1],[hx-8,hy+56,1],[hx+40,hy+40,1],[170,-80,1],[-140,-70,1]]],],rm,{seed:611});
  hind(0,-4,C.CAT,620);front(.25,-4,C.CAT,626);
  H34(hx+8,hy,.56,{t,rim:[rm[0],rm[1]*1.5,rm[2],rm[3]],ww:1.3,...(o.head||{})},false,o.hr||0)}
// ---- seen from behind, sitting, base on y=0
function headBack(t,fx,o,rm){const ear=(k,tw)=>at(k*52+fx*14,-50,1,()=>body([[k*-38,16,1],[k*-20,-44],[k*14,-112],[k*20,-114],[k*32,-66],[k*36,20,1]],[[[[k*4,-116,1],[k*40,-116,1],[k*40,30,1],[k*14,20,1],[k*20,-50,1]]]],rm,{seed:655+k}),k*(.1+tw*.45)+fx*.08);ear(-1,o.earL||0);ear(1,o.earR||0);
  if(Math.abs(fx)>.28){const k=Math.sign(fx);fill([[k*70,10],[k*(96+Math.abs(fx)*12),30],[k*(92+Math.abs(fx)*10),54],[k*60,66]],C.CAT,{seed:651,amp:.4});for(let i=0;i<4;i++)ink([[k*96,32+i*7],[k*140,24+i*12],[k*186,30+i*20+Math.sin(t*8+i)*3]],2.2,{seed:652+i,col:C.WHISK,t0:.8,t1:.05})}
  body([[-86,-16],[-70,-60],[-34,-82],[6,-84],[44,-78],[76,-54],[88,-12],[84+Math.max(0,fx)*16,26],[58+Math.max(0,fx)*14,60],[26,80],[-26,80],[-58+Math.min(0,fx)*14,60],[-84+Math.min(0,fx)*16,28]],[[[[-30+fx*30,-90,1],[fx*40,-50],[-16+fx*30,-10,1],[20+fx*20,30],[-4,90,1],[120,90,1],[120,-20,1],[60,-34,1],[54,-90,1]]]],rm,{seed:658})}
function catBack(o={}){const t=o.t||0,rm=o.rim||RL,br=Math.sin(t*2.1)*2,hx=o.hx||0,fx=o.fx||0,s=o.ts??1,hy=(o.hy||0)*.6;
  catTail(tailPts(s*54,-18,s>0?.2:Math.PI-.2,s*-.05,t,{a:o.ta??.34,w:o.tv??2.7,n:7,l:32}),{rim:rm,seed:640,w0:29,w1:24,sd:-s});
  body([[-84,-4],[-102,-50],[-92,-108],[-64,-160],[-52,-206-br],[-34,-244-br+hy],[-30,-276-br+hy],[30,-276-br+hy],[34,-244-br+hy],[52,-206-br],[64,-160],[92,-108],[102,-50],[84,-4],[0,3]],
    [[[[-6,-290,1],[22,-240],[-10,-196,1],[12,-150],[-14,-90,1],[8,10,1],[120,10,1],[120,-60,1],[74,-120],[58,-170,1],[70,-290,1]]],[[[-70,-30,1],[-54,-84],[-30,-64,1],[-36,10,1],[-74,10,1]]]],rm,{seed:641});
  at(hx,-298-br+(o.hy||0),.56,()=>headBack(t,fx,o,rm),o.tilt||0)}
// ---- walking away, seen from behind and a little above; hind paws on y=0
function catAway(o={}){const t=o.t||0,p=o.p||0,g=o.g??1,rm=o.rim||RL,s=Math.sin(p*TAU),c=Math.cos(p*TAU),sw=s*5*g,oc={...OC,open:true},SX=70;
  const leg=(x,y0,ph,tx,top,w0,w1,c0,sd,lit)=>{const q=Math.sin((p+ph)*TAU),z=Math.cos((p+ph)*TAU),l=Math.max(0,q)*26*g,dx=z*9*g,dy=-z*17*g,X=x+dx,Y=y0+dy-l;shape(ell(X+2,Y-8,14.5,9.5,0,9),c0,{seed:sd+1,ink:3,ic:C.CATI,amp:.3,rim:rm});if(l>10)fill(ell(X,Y-4,8,4.6,0,8),'#7d6350',{seed:sd+2,amp:.3});limb([[tx,top],[lerp(tx,X,.55)+5,lerp(top,Y,.55)-l*.3],[X,Y-14]],w0,w1,c0,{seed:sd,...oc,amp:.5,rim:lit?rm:null,in:()=>c0==C.CAT&&fill([[tx-4,top-40,1],[tx+50,top-40,1],[X+40,Y,1],[X+1,Y,1],[lerp(tx,X,.5)+12,lerp(top,Y,.5),1]],C.CATD,{seed:sd+3,amp:.5})})};
  leg(SX-28,-74,.75,SX-26+sw*.4,-180,40,18,C.CATD,664,0);leg(SX+34,-62,.25,SX+34+sw*.4,-180,44,19,C.CAT,667,1);
  const hx=SX+20+(o.hx||0)+sw*.4,hy=-274+Math.abs(c)*4*g+(o.hy||0);limb([[SX+2,-196],[hx-2,hy+24]],74,48,C.CAT,{seed:670,...oc,rim:rm,in:()=>fill([[SX+4,-170,1],[SX+10,hy+10,1],[SX+90,hy,1],[SX+90,-150,1]],C.CATD,{seed:671,amp:.5})});
  body([[-54+sw,-92],[-62+sw,-140],[-46+sw,-184],[2,-214],[SX-16,-232],[SX+32,-222],[SX+52,-184],[SX+38,-142],[SX-2,-112],[36+sw,-84],[-22+sw,-76]],[[[[SX+80,-210,1],[SX+10,-196,1],[30,-160,1],[44,-128],[10,-60,1],[SX+80,-60,1]]],[[[-10+sw,-150,1],[10+sw,-176,1],[22+sw,-130,1],[2+sw,-70,1],[-20+sw,-70,1]]]],rm,{seed:680});
  at(hx,hy,.52,()=>headBack(t,o.fx??.3,o,rm),(o.fx||0)*.1);
  leg(34,-9,0,31+sw,-116,58,19,C.CAT,694,1);leg(-32,0,.5,-29+sw,-112,58,19,C.CAT,690,0);
  catTail(tailPts(-14+sw,-152,-2.25,.13,t,{a:.2,w:5,n:7,l:29}),{rim:rm,seed:698,w0:25,w1:21})}
// ---- stretched along a branch, facing left; the branch runs under y=0
function catBranch(o={}){const t=o.t||0,rm=o.rim||RL,br=Math.sin(t*2)*2;
  catTail(tailPts(126,-26,.9,.12,t,{a:.3,w:2.5,n:7,l:31,k:i=>i<4?1:-1.6}),{rim:rm,seed:700,w0:27,w1:22});
  limb([[96,-30],[88,10],[72,38]],42,19,C.CATD,{seed:701,...OC,rim:rm});limb([[-80,-26],[-102,10],[-114,34]],34,19,C.CATD,{seed:706,...OC,rim:rm});
  const hx=-150+(o.hx||0),hy=-134+(o.hy||0);
  body([[-122,-26],[-146,-64],[hx-2,hy+44],[hx+2,hy],[hx+44,hy-4],[-82,-98-br],[-20,-84-br],[56,-94-br],[120,-80],[142,-38],[122,4],[40,6],[-60,6],[-108,-2]],[[[[-170,-60,1],[-96,-70,1],[-60,-34,1],[-10,-46,1],[30,-14],[74,-30,1],[150,-30,1],[150,20,1],[-170,20,1]]],[[[36,-64,1],[74,-86,1],[112,-60,1],[96,10,1],[48,10,1],[62,-30,1]]]],rm,{seed:702});
  const P=o.paw||[-96,44];limb([[-74,-34],[lerp(-70,P[0],.55)+6,lerp(-30,P[1],.5)+8],P],40,19,C.CAT,{seed:711,...OC,open:true,rim:rm});shape(ell(P[0]-3,P[1]+3,15,11.5,.2,9),C.CAT,{seed:712,ink:3,ic:C.CATI,rim:rm,amp:.4});
  H34(hx,hy,.6,{t,rim:[rm[0],rm[1]*1.5,[-rm[2][0],rm[2][1]],rm[3]],ww:1.3,...(o.head||{})},true,o.hr||0)}
// ---- from above, nose toward +x
function catTop(t,s=1){ctx.save();ctx.scale(s,s);catTail(tailPts(-26,0,Math.PI,.0,t,{a:.5,w:4,n:6,l:9}),{w0:8,w1:7,rim:[C.RIM,3,[0,-1]]});const S=(P,d)=>shape(P,C.CATD,{seed:d,ink:2.6,ic:C.CATI,amp:.3,rim:[C.RIM,4,[0,-1]]});S(ell(-4,0,27,13,0,10),1);S([[22,-12,1],[28,-21,1],[35,-7,1]],3);S([[22,12,1],[28,21,1],[35,7,1]],4);S(ell(29,0,13,12.5,0,9),5);ctx.restore()}
// ---- foreleg reaching in, paw at 0,0, leg comes from direction a
function catPaw(t,a,l,o={}){const c=Math.cos(a),s=Math.sin(a),sp=o.spread||0,rm=o.rim||[C.RIM,13,[.2,-1]];
  limb([[c*l,s*l],[c*l*.5-s*16,s*l*.5+c*16],[c*40,s*40]],112,72,C.CAT,{seed:720,...OC,ink:5,rim:rm,open:true,in:()=>fill([[c*l,s*l+8,1],[c*l*.55,s*l*.55+34],[c*l*.45,s*l*.45+12,1],[c*120,s*120+30],[0,20,1],[0,160,1],[c*l,s*l+200,1]],C.CATD,{seed:721,amp:1})});
  const B=b=>[Math.cos(b),Math.sin(b)];shape(ell(c*12,s*12,54,44,a,14),C.CAT,{seed:722,ink:5,ic:C.CATI,rim:rm});for(let i=-1;i<=1;i++){const b=B(a+Math.PI+i*(.46+sp*.14));shape(ell(b[0]*34,b[1]*34,23,17.5,a+i*.3,10),C.CAT,{seed:724+i,ink:4,ic:C.CATI,rim:[rm[0],8,[.1,-1]]})}fill(ell(c*16,s*16,38,33,a,10),C.CAT,{seed:729,amp:.6})}
