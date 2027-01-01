// ---------- 2 on the ferry rail ----------
function deckSky(t,m){bg(C.GOLD);fill([[-200,-200,1],[2200,-200,1],[2200,60],[1700-m*.1,120],[1300-m*.1,70],[860-m*.1,170],[420-m*.1,130],[-200,230]],C.SAGE,{seed:1,amp:9});fill(ell(2010,420,560,360,0,16),C.AMBER,{seed:2,amp:8});
  dry([[300-m*.3,210],[800-m*.3,232],[1400-m*.3,190],[2200-m*.3,220]],40,C.SAGE,{seed:5,d:.45,run:190});dry([[700-m*.4,330],[1200-m*.4,350],[2100-m*.4,330]],30,C.AMBER,{seed:6,d:.4,run:160});
  const hz=560;island(1150-m*.6,hz,520,120,21,C.SEA3);island(1830-m*.6,hz,460,92,22,C.SEA3);island(330-m*.6,hz,560,130,27,C.SEA3);
  fill([[-200,hz,1],[2200,hz,1],[2200,1300,1],[-200,1300,1]],C.SEA2,{seed:23,amp:1});
  glitter(1760,hz+6,960,u=>130+u*240,C.GOLD,{t:t*2,seed:43,g0:10,g1:34,w0:4,w1:16,n:3});glitter(1760,hz+6,900,u=>60+u*110,C.CREAM,{t:t*2.2,seed:44,g0:12,g1:38,w1:12,n:2,gapAt:.2});
  for(let i=0;i<26;i++){const u=i/26,x=((h1(i*7)*2400-m*(1.5+u*9))%2400+2400)%2400-200;dash(x,hz+14+u*u*440,110+u*260,3+u*8,i%3?C.SEA:C.SEA3)}
  island(1900-m*1.9,hz+26,760,214,24,C.MOSS,{lit:C.GOLD,lw:16,dir:[-.6,-.7],tex:C.NIGHT,sk:1.1})}
function S_deck(t,T){const m=t*60,by=Math.sin(t*1.9)*7;cam(960,540,1.02+t*.012,()=>{deckSky(t,m);
  // wash along the hull
  for(let i=0;i<9;i++){const u=((i/9-t*.55)%1+1)%1;fill(ell(-40+u*2060,1052-Math.abs(Math.sin(u*9+t*5))*26,120,20,0,9),C.CREAM,{seed:i+300,amp:5})}
  shape([[-60,-60,1],[250,-60,1],[268,1200,1],[-60,1200,1]],C.NIGHT,{seed:30,ink:0,rim:[C.GOLD,13,[1,0]],in:()=>{scrib(-60,0,340,1100,1.5,C.DARK,{seed:31,gap:30,d:.3});streak((t-.35)/.5,420,-260,70,-160,C.SAGE,.8);streak((t-1.25)/.5,420,-260,46,-160,C.SAGE,.7)}});
  const fl=Math.sin(t*17)>.72?C.GOLD:C.AMBER;shape([[24,170],[60,140],[150,140],[184,172],[184,330],[150,362],[60,362],[24,330]],fl,{seed:33,ink:7,in:()=>{fill([[0,120,1],[90,120,1],[140,400,1],[0,400,1]],C.GOLD,{seed:34})}});ink([[24,250],[184,250]],6,{seed:35});
  for(let i=0;i<8;i++)dash(222,60+i*130,10,10,C.INK);
  ink([[118,430],[118,500]],5,{seed:36});at(118,500,1,()=>{const Q=fill(ell(0,100,98,98),C.CREAM,{seed:37});clip(Q,()=>{for(let k=0;k<4;k++){const a=k*Math.PI/2+.5,c=b=>[Math.cos(a+b),Math.sin(a+b)];fill(corners([[c(-.24)[0]*20,100+c(-.24)[1]*20],[c(-.24)[0]*120,100+c(-.24)[1]*120],[c(.24)[0]*120,100+c(.24)[1]*120],[c(.24)[0]*20,100+c(.24)[1]*20]]),C.HOTD,{seed:38+k})}});outline(Q,5.5,{seed:38});outline(fill(ell(0,100,50,50),C.NIGHT,{seed:42}),5,{seed:43})},Math.sin(t*3.1)*.11)});
  cam(960,540-by,1.03+t*.03,()=>{const rail=(y,w,s)=>limb([[200,y+14],[960,y],[2060,y-20]],w,w,s==92?C.SAGE:C.OLV,{seed:s,ink:4.6,amp:1.4,rim:[C.AMBER,w*.34,[.2,-1]]});
    for(let i=0;i<6;i++){const x=340+i*330;limb([[x,880],[x+2,1300]],17,17,C.OLV,{seed:80+i,ink:4,rim:[C.GOLD,7,[1,0]]})}rail(1010,13,90);rail(1110,13,91);rail(884,32,92);
    // four paws along the handrail, then a stop to look at the gull
    const u=clamp(t/1.45),d=350*(u-.5*Math.max(0,(u-.55)/.45)**2*.45),g=1-io((t-1.15)/.3),x=640+d;
    gull(1560+Math.sin(t*2.2)*46-t*26,330+Math.sin(t*3.4)*30,1.9,t,-.1+Math.sin(t*3)*.08,{f:10});
    at(x,870-(x-640)*.014,1.86,()=>catSide({t,p:d/(CAT_STEP*1.86)+.1,g:Math.max(.0,g),wind:1,ta:-2.35,tc:.17,tw:.2,tv:5.4,hy:-6*io((t-1.1)/.4),head:{fx:lerp(.62,.82,io((t-1)/.35)),fy:lerp(0,-.42,io((t-1)/.35)),gx:.5,blink:pulse(t,.55,.22)*1.25,pupil:lerp(.35,.9,io((t-1)/.3)),earL:-.15+pulse(t,1.05,.3)*.5,earR:.1+pulse(t,1.55,.25)*.8,wind:.7}}));
    for(let i=0;i<7;i++){const q=(t*1.3+i*.37)%1;fill(ell(1180+i*120-q*160,1040-Math.sin(q*3.1)*(110+h1(i)*120),5+h1(i+3)*5,6,0,7),C.CREAM,{seed:i,amp:.6,step:3})}})}
// ---------- 2b face to face ----------
function S_face(t,T){const m=130+t*240;cam(960,540,1.0+t*.022,()=>{deckSky(t*1.3,m);
  for(let i=0;i<5;i++){const x=((i*520-t*420)%2600+2600)%2600-300;limb([[x,720],[x+4,1300]],34,34,C.OLV,{seed:80+i,ink:5,rim:[C.GOLD,10,[1,0]]})}
  limb([[-200,842],[960,832],[2200,822]],46,46,C.SAGE,{seed:90,ink:6,rim:[C.AMBER,13,[.1,-1]]});
  const g1=(t-.1)/1.1;if(g1<1)gull(lerp(2060,-200,g1),250-Math.sin(g1*3)*90,2.5,t,.05,{f:9});
  const sh=pulse(t,.62,.55),turn=io((t-1.0)/.4),by=Math.sin(t*2.3)*7,rm=[C.GOLD,13,[.85,-.45],.12];
  const fx=lerp(lerp(.7,-.35,io(t/.9)),.08,turn),fy=lerp(-.3,.05,turn);
  // shoulders
  {const Q=fill([[430,1260,1],[500,1060],[610,920],[700,800],[930,760],[1170,800],[1290,920],[1380,1060],[1440,1260,1]],C.CAT,{seed:400,amp:3});clip(Q,()=>{fill([[640,760],[930,800],[1230,760],[1180,930],[1000,1040],[860,1040],[680,930]],C.CATD,{seed:401,amp:5});coat([[620,1030,150,110,34],[1250,1030,150,110,34],[930,1060,160,50,26]],[Math.sin(t*9)*.2-.1,1],{seed:402,l:58,w:5})});rim(Q,C.GOLD,20,[.85,-.45],{seed:403,th:.12});outline(Q,8,{seed:404,col:C.CATI});tufts(Q,54,[-.1,1],{seed:405,gap:50,w:6,test:(x,y)=>y>850&&y<1120})}
  at(935+fx*26,560+by,3.55,()=>catHead({t,fx,fy,wind:lerp(1,.45,turn),fur:1,ww:1.1,rim:[C.GOLD,5.5,[.85,-.45],.12],gx:lerp(lerp(.9,-.9,clamp(g1*1.2)),0,turn),blink:clamp(pulse(t,1.36,.5)*1.35+pulse(t,.12,.2)*1.2),pupil:lerp(lerp(.85,.12,sh),.75,turn),earL:pulse(t,.45,.25)*-.8+pulse(t,1.15,.3)*.25,earR:pulse(t,.8,.25)*.8+pulse(t,1.15,.3)*-.25,whisk:pulse(t,1.02,.3),mouth:0}));
  });
  streak((t-.38)/.62,2150,-420,70,-330,C.CREAM,.9);streak((t-.45)/.62,2150,-420,26,-330,C.CREAM,.9);streak((t-1.42)/.5,2200,-420,40,-330,C.AMBER,.85)}
// ---------- 5 art on the shore ----------
function S_shore(t,T){cam(930+t*18,540,1.04+t*.006,()=>{bg(C.SAGE);const hz=520;
  fill(ell(1330,520,760,420,0,18),C.GOLD,{seed:2,amp:8});fill(ell(1360,520,430+Math.sin(t*2.2)*5,262,0,16),C.AMBER,{seed:3,amp:6});
  dry([[-40+t*10,120],[620+t*10,90],[1300+t*10,130],[2100,100]],64,C.OLV,{seed:5,d:.45,run:190});dry([[-140+t*16,290],[420+t*16,270],[820+t*16,300]],40,C.OLV,{seed:6,d:.42,run:150});
  island(200,hz,760,150,51,C.SEA3);island(1000,hz,420,96,52,C.SEA3);island(1800,hz,520,170,53,C.SEA3,{pw:1.5});
  fill([[-200,hz,1],[2200,hz,1],[2200,1200,1],[-200,1200,1]],C.SEA2,{seed:54,amp:1});for(let i=0;i<26;i++)dash(h1(i)*2100-60+vn(t*.9+i,i)*30,hz+8+i*i*.33,90+i*7,3+i*.25,i%2?C.SEA3:C.SEA);
  glitter(1380,hz+5,740,u=>230+u*160,C.CREAM,{t:t*1.9,seed:55,g0:9,g1:20,w0:4,w1:10,n:3});
  at(520+t*20,hz+36+Math.sin(t*2.4)*3,.3,()=>ferrySide(),Math.sin(t*1.8)*.01);
  // one wave runs up the sand and slides back
  const wv=k=>Math.sin(t*1.9+k-.9)*26;const edge=(dy,sg)=>[[-200,760+wv(0)+dy,1],[120,752+wv(.3)*1.1+dy],[460,736+wv(.55)+dy],[800,722+wv(.9)*1.15+dy],[1120,714+wv(1.1)+dy],[1460,698+wv(1.4)*1.1+dy],[2200,660+wv(1.8)+dy,1],[2200,1300,1],[-200,1300,1]];
  const Q=fill([[-200,812,1],[300,790],[800,770],[1300,750],[2200,706,1],[2200,1300,1],[-200,1300,1]],C.GOLD,{seed:58,amp:4});
  fill([[-200,836,1],[300,812],[800,792],[1300,770],[2200,726,1],[2200,600,1],[-200,640,1]],'#b08f42',{seed:57,amp:5});
  ctx.save();const E0=smooth(edge(0),true);ctx.beginPath();ctx.rect(-300,hz,2700,900);const R0=rough(E0,6,56);R0.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.clip('evenodd');fill([[-200,640,1],[2200,600,1],[2200,870,1],[-200,870,1]],C.SEA3,{seed:59,amp:1});ctx.restore();
  inkQ(smooth(edge(0).slice(0,7),false),15,{seed:56,col:C.CREAM,j:4});inkQ(smooth(edge(-24).slice(0,7),false),6,{seed:66,col:C.CREAM,j:6});
  fill([[-200,hz,1],[2200,hz,1],[2200,hz+2,1],[-200,hz+2,1]],C.SEA3,{seed:1,amp:.5});
  const A=[];for(let i=0;i<6;i++)A.push({x:1500-i*196,y:808+i*27,rx:112+i*30,ry:214+i*74+14*Math.sin(t*1.5+i*.8),w:25+i*6});
  clip(Q,()=>{for(const a of A){dry([[a.x-a.rx,a.y+4],[a.x-a.rx-190,a.y+110],[a.x-a.rx-420,a.y+230]],a.w*1.5,C.OLV,{seed:60+a.x,d:.95,run:120});dry([[a.x+a.rx,a.y+4],[a.x+a.rx-150,a.y+90],[a.x+a.rx-420,a.y+250]],a.w*1.3,C.OLV,{seed:61+a.x,d:.95,run:120})}
    for(let i=0;i<70;i++)dash(h1(i)*2100,800+h1(i+90)*340,16+h1(i+5)*40,2.5,i%3?C.SAGE:C.AMBER,.03);for(let i=0;i<9;i++)if(vn(t*3+i*2,i)>.45)at(h1(i+7)*1900,830+h1(i+17)*230,1,()=>{dash(0,0,26,4,C.CREAM);dash(0,0,26,4,C.CREAM,1.57)})});
  const hoop=(a,i)=>{const n=26,out=arc(a.x,a.y,a.rx,a.ry,Math.PI,TAU,n),inn=arc(a.x+a.w*.16,a.y,a.rx-a.w,a.ry-a.w*1.12,TAU,Math.PI,n),D=a.w*1.5,cn=(p,k)=>k==0||k==n-1?[p[0],p[1],1]:p;
    const gl=pulse(t,1.95+i*.1,.5)+pulse(t,2.75+(5-i)*.08,.5);const bk=inn.map(p=>[p[0]-D*.7,p[1]-D*.26]);shape([...inn.map(cn),...bk.reverse().map(cn)],C.HOTD,{seed:70+i,ink:0,amp:1});
    shape([...out.map(cn),...inn.map(cn)],gl>.5?'#c6d94a':C.HOT,{seed:80+i,ink:4.8,k:3,amp:1.6,rim:['#e2ea84',a.w*(.42+gl*.3),[.75,-.65],.2],in:()=>{if(gl<.5)scrib(a.x-a.rx,a.y-a.ry,a.rx*.9,a.ry,1.4,C.HOTD,{seed:90+i,gap:13,d:.2,g:2.6})}})};
  A.forEach((a,i)=>hoop(a,i));
  // the olive rolls in, the cat trots after it, then looks up and forgets it
  const S=1.16,ou=eo(t/1.9),ox=lerp(830,1610,ou),oy=1000-ou*20-Math.abs(Math.sin(t*9))*22*Math.max(0,1-t/1.1);
  const q=clamp(t/2.05),d=780*(q-Math.pow(Math.max(0,q-.5),2)*1.0)*.86,x=420+d,y=1004-d*.016,v=q<1?(q<.5?1:1-(q-.5)*1.6):0,g=clamp(v*1.1)*(1-io((t-1.75)/.3)),up=io((t-1.95)/.4);
  const W=CAT_STEP*S*.5;for(let k=0;k<22;k++){const px=380+k*W*.52;if(px<x-96){const py=1006-(px-420)*.016+(k%2?-9:5);at(px,py,1,()=>{fill(ell(0,0,9,6,0,7),C.OLV,{seed:k,amp:.7,step:3});for(let j=-1;j<2;j++)fill(ell(11,j*5.5,3.2,2.6,0,6),C.OLV,{seed:k+j,amp:.3,step:3})})}}
  dry([[x-90,y+2],[x-210,y+34],[x-360,y+74]],44,C.OLV,{seed:99,d:.8,run:140});fill(ell(ox-16,oy+ (1000-ou*20-oy)+16,30,6),C.OLV,{seed:98,amp:1});olive(ox,oy,23,(ox-830)/23);
  at(x,y,S,()=>catSide({t,p:d/(CAT_STEP*S),g,wind:.25+.4*g,ta:lerp(-2.5,-2.2,up),tc:lerp(.16,.23,up),tw:.2,tv:lerp(5,2.6,up),hy:-10*up,hx:-6*up,crouch:(1-up)*.12,hr:-.16*up,head:{fx:lerp(.66,.1,up),fy:lerp(.35,-1,up),gy:lerp(.5,-.8,up),gx:lerp(.6,-.2,up),pupil:lerp(.7,1,up),blink:pulse(t,2.72,.24)*1.25,earL:lerp(-.05,.22,up)+pulse(t,3.05,.22)*-.7,earR:lerp(.05,-.16,up)}}));
  // sand flicked from the paws
  if(g>.5)for(let i=0;i<5;i++){const u=(t*3+i*.2)%1;dash(x-120-u*50-i*6,y-4-Math.sin(u*3.1)*24,9,4,C.AMBER,.6)}
  });
  cam(960+t*34,540,1.05,()=>{shape([[-260,1060],[40,998],[300,1030],[520,1090],[700,1220,1],[-260,1220,1]],C.DARK,{seed:95,ink:0,rim:[C.SAGE,10,[.4,-.9]]});for(let i=0;i<30;i++){const x=-60+i*15,gust=Math.pow(Math.max(0,Math.sin(t*2.6-i*.12)),2)*.42,a=-1.5+vn(i,7)*.5+vn(t*1.9+i*.2,8)*.16+gust,l=70+h1(i)*110;limb([[x,1070],[x+Math.cos(a)*l*.5,1060+Math.sin(a)*l*.5],[x+Math.cos(a+.3+gust*.5)*l,1060+Math.sin(a+.3+gust*.5)*l]],7,1,C.DARK,{seed:i,ink:0,amp:.5})}});
  gull(300+t*160,260-t*34,1.1,t+.4,-.12);gull(190+t*150,330-t*26,.8,t,-.1)}
