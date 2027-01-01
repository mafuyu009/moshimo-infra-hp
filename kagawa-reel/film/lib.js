// Hand-inked drawing kit: rough fills, tapered ink, bristle strokes, rim light, line boil, paper grain.
const W=1920,H=1080,TAU=Math.PI*2;
const C={INK:'#11130a',DARK:'#191d11',NIGHT:'#252c1d',MOSS:'#384126',OLV:'#57613a',SAGE:'#838b4c',RUST:'#70402a',SKIN:'#bd7846',
 GOLD:'#dcb04a',AMBER:'#f2d584',CREAM:'#f5ecd2',HOT:'#aabf2b',HOTD:'#66761c',SEA:'#1f2c28',SEA2:'#314339',SEA3:'#56695a',MATCHA:'#9dac3c'};
let ctx,BOIL=0;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,u)=>a+(b-a)*u,map=(x,a,b,c,d)=>lerp(c,d,clamp((x-a)/(b-a)));
const io=u=>{u=clamp(u);return u*u*(3-2*u)},eo=u=>1-Math.pow(1-clamp(u),3),ei=u=>Math.pow(clamp(u),3);
function h1(n){n=(n|0)^0x9e3779b9;n=Math.imul(n^(n>>>16),0x21f0aaad);n=Math.imul(n^(n>>>15),0x735a2d97);return((n^(n>>>15))>>>0)/4294967296}
function vn(x,s){const i=Math.floor(x),f=x-i,u=f*f*(3-2*f),k=Math.round(s)*104729;const a=h1(i*7919+k),b=h1((i+1)*7919+k);return(a+(b-a)*u)*2-1}
function rng(s){let a=(s*2654435761)|0;return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}}
// Catmull-Rom through points; third element 1 marks a corner
function smooth(P,closed=true,step=7){
  const n=P.length,out=[],m=closed?n:n-1,g=i=>closed?P[(i+n)%n]:P[clamp(i,0,n-1)];
  for(let i=0;i<m;i++){const p0=g(i-1),p1=g(i),p2=g(i+1),p3=g(i+2),d=Math.hypot(p2[0]-p1[0],p2[1]-p1[1]);if(d<.01)continue;
    const k=Math.max(1,Math.ceil(d/step));
    const sc=(a,b,c)=>{let tx=(c[0]-a[0])/2,ty=(c[1]-a[1])/2;const L=Math.hypot(tx,ty);if(L>d){tx*=d/L;ty*=d/L}return[tx,ty]};
    const m1=p1[2]?[p2[0]-p1[0],p2[1]-p1[1]]:sc(p0,p1,p2),m2=p2[2]?[p2[0]-p1[0],p2[1]-p1[1]]:sc(p1,p2,p3);
    for(let j=0;j<k;j++){const u=j/k,u2=u*u,u3=u2*u,a=2*u3-3*u2+1,b=u3-2*u2+u,c=-2*u3+3*u2,e=u3-u2;
      out.push([a*p1[0]+b*m1[0]+c*p2[0]+e*m2[0],a*p1[1]+b*m1[1]+c*p2[1]+e*m2[1]])}}
  if(!closed)out.push(P[n-1].slice(0,2));return out}
const corners=P=>P.map(p=>[p[0],p[1],1]);
function normals(Q,closed){const n=Q.length,N=[];let s=0;for(let i=0;i<n;i++){const a=Q[closed?(i-1+n)%n:Math.max(0,i-1)],b=Q[closed?(i+1)%n:Math.min(n-1,i+1)];
  let x=b[0]-a[0],y=b[1]-a[1];const L=Math.hypot(x,y)||1;if(i)s+=Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1]);N.push([y/L,-x/L,s])}return N}
function rough(Q,amp,seed,closed=true){if(!amp)return Q;const N=normals(Q,closed);return Q.map((p,i)=>{const s=N[i][2];
  const d=amp*(.75*vn(s/95,seed)+.4*vn(s/21,seed+7)+.28*vn(s/7,seed+13)+.42*vn(s/60,seed+101+BOIL*17));return[p[0]+N[i][0]*d,p[1]+N[i][1]*d]})}
function trace(Q,closed=true){ctx.beginPath();Q.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));if(closed)ctx.closePath()}
function area(Q){let a=0;for(let i=0;i<Q.length;i++){const p=Q[i],q=Q[(i+1)%Q.length];a+=p[0]*q[1]-q[0]*p[1]}return a/2}
function fill(P,col,o={}){const Q=rough(smooth(P,true,o.step||7),o.amp??2.4,o.seed??1);trace(Q);ctx.fillStyle=col;ctx.fill();return Q}
function clip(Q,f){ctx.save();trace(Q);ctx.clip();f();ctx.restore()}
// tapered ink ribbon
function inkQ(Q,w,o={}){const n=Q.length;if(n<2)return;const N=normals(Q,false),L=N[n-1][2],s=o.seed??3,col=o.col||C.INK,t0=o.t0??.25,t1=o.t1??.25,tl=Math.min(o.tl||70,L*.45);
  const A=[],B=[];for(let i=0;i<n;i++){const d=N[i][2];let k=Math.min(lerp(t0,1,clamp(d/tl)),lerp(t1,1,clamp((L-d)/tl)));
    let ww=w*k*(.86+.3*vn(d/70,s)+.16*vn(d/9,s+5)+.12*vn(d/40,s+40+BOIL*11));if(o.light){const nl=N[i][0]*o.light[0]+N[i][1]*o.light[1];ww*=1-.55*nl}
    const j=(o.j??1.1)*(vn(d/55,s+60+BOIL*13)+.5*vn(d/130,s+2));const x=Q[i][0]+N[i][0]*j,y=Q[i][1]+N[i][1]*j;ww=Math.max(.35,ww)/2;
    A.push([x+N[i][0]*ww,y+N[i][1]*ww]);B.push([x-N[i][0]*ww,y-N[i][1]*ww])}
  trace(A.concat(B.reverse()));ctx.fillStyle=col;ctx.fill()}
function ink(P,w=5,o={}){inkQ(smooth(P,false,o.step||6),w,o)}
// closed outline in 2-4 strokes with small breaks, heavier on the shadow side
function outline(Q,w=5,o={}){const n=Q.length,r=rng((o.seed??3)*31+5),k=o.k||2+Math.floor(r()*2),st=Math.floor(r()*n),cw=area(Q)>0?1:-1;let a=0;
  for(let i=0;i<k;i++){const b=i==k-1?n:Math.floor(n*(i+1)/k+(r()-.5)*n*.08),g=Math.floor((r()<.5?0:1)*Math.min(n*.012,5)),seg=[];for(let j=a+g;j<=b+(r()<.4?2:0);j++)seg.push(Q[(st+j)%n]);
    inkQ(seg,w,{...o,seed:(o.seed??3)+i*9,light:o.L?[o.L[0]*cw,o.L[1]*cw]:null,t0:.35,t1:.3});a=b}}
// light catching the edge that faces dir
function rim(Q,col,w,dir,o={}){const N=normals(Q,true),n=Q.length,cw=area(Q)>0?1:-1,s=o.seed??5,I=[];for(let i=0;i<n;i++){const d=N[i][2];
    const f=clamp((N[i][0]*cw*dir[0]+N[i][1]*cw*dir[1]-(o.th??.25))/(1-(o.th??.25)));const ww=w*Math.pow(f,.6)*(.8+.4*vn(d/60,s)+.2*vn(d/17,s+4)+.14*vn(d/6,s+6+BOIL*7));
    I.push([Q[i][0]-N[i][0]*cw*ww,Q[i][1]-N[i][1]*cw*ww])}
  clip(Q,()=>{ctx.beginPath();Q.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();I.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.fillStyle=col;ctx.fill('evenodd')})}
// bristle stroke
function dry(P,w,col,o={}){const Q=smooth(P,false,8),N=normals(Q,false),n=Q.length,L=N[n-1][2]||1,s=o.seed??9,d=o.d??.5,b=Math.max(2,Math.round(w/(o.g||3.2)));ctx.fillStyle=col;ctx.strokeStyle=col;ctx.lineCap='round';
  for(let k=0;k<b;k++){const r=h1(s*977+k*131),off=((k+.5)/b-.5)*w+(r-.5)*3;ctx.lineWidth=1.1+h1(s*13+k*7)*(o.lw||2.2);ctx.beginPath();let on=false;
    for(let i=0;i<n;i++){const u=N[i][2]/L,e=Math.min(1,u/.12+.25,(1-u)/.25+.15),v=vn(N[i][2]/(o.run||70)+k*3.7,s+k)*.5+.5;
      const vis=v<d*e+ .12*vn(N[i][2]/20,s+k+BOIL*19);const x=Q[i][0]+N[i][0]*off,y=Q[i][1]+N[i][1]*off;if(vis){if(on)ctx.lineTo(x,y);else ctx.moveTo(x,y)}on=vis}
    ctx.stroke()}}
// scribbled shading inside a box
function scrib(x,y,w,h,ang,col,o={}){const s=o.seed??21,g=o.gap||16,n=Math.ceil((Math.abs(w*Math.sin(ang))+Math.abs(h*Math.cos(ang)))/g)+2,cx=x+w/2,cy=y+h/2,l=Math.hypot(w,h)/2,c=Math.cos(ang),q=Math.sin(ang);
  for(let i=0;i<n;i++){const o2=(i-n/2)*g+vn(i*.9,s)*g*.5,a=-l*(.55+.45*h1(s+i*3)),b=l*(.55+.45*h1(s+i*5));const px=cx-q*o2,py=cy+c*o2;
    dry([[px+c*a,py+q*a],[px+c*(a+b)/2+vn(i,s+1)*6,py+q*(a+b)/2+vn(i,s+2)*6],[px+c*b,py+q*b]],o.w||g*.8,col,{seed:s+i,d:o.d??.35,run:o.run||60,g:o.g})}}
function shape(P,col,o={}){const s=o.seed??1,Q=fill(P,col,{amp:o.amp,seed:s,step:o.step});if(o.in)clip(Q,()=>o.in(Q));if(o.rim)rim(Q,o.rim[0],o.rim[1],o.rim[2],{seed:s+3,th:o.rim[3]});if(o.ink!==0)outline(Q,o.ink||5,{seed:s+2,col:o.ic,L:o.L,k:o.k});return Q}
const ell=(x,y,rx,ry,rot=0,n=14,a0=0)=>Array.from({length:n},(_,i)=>{const a=a0+i/n*TAU,c=Math.cos(a)*rx,s=Math.sin(a)*ry;return[x+c*Math.cos(rot)-s*Math.sin(rot),y+c*Math.sin(rot)+s*Math.cos(rot)]});
const arc=(x,y,rx,ry,a0,a1,n=14)=>Array.from({length:n},(_,i)=>{const a=lerp(a0,a1,i/(n-1));return[x+Math.cos(a)*rx,y+Math.sin(a)*ry]});
const box=(x,y,w,h)=>corners([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]);
function cam(x,y,z,f,r=0){ctx.save();ctx.translate(W/2,H/2);ctx.rotate(r);ctx.scale(z,z);ctx.translate(-x,-y);f();ctx.restore()}
function at(x,y,s,f,r=0){ctx.save();ctx.translate(x,y);ctx.rotate(r);ctx.scale(Array.isArray(s)?s[0]:s,Array.isArray(s)?s[1]:s);f();ctx.restore()}
function bg(c){ctx.fillStyle=c;ctx.fillRect(-600,-600,W+1200,H+1200)}
// tapered dash used for glitter, needles, ripples
function dash(x,y,l,w,col,rot=0){ctx.save();ctx.translate(x,y);if(rot)ctx.rotate(rot);ctx.beginPath();ctx.moveTo(-l/2,0);ctx.quadraticCurveTo(-l*.1,-w*.62,l/2,-w*.06);ctx.quadraticCurveTo(l*.08,w*.6,-l/2,0);ctx.fillStyle=col;ctx.fill();ctx.restore()}
function glitter(cx,y0,y1,wf,col,o={}){const s=o.seed??41;let y=y0,i=0;while(y<y1){const u=(y-y0)/(y1-y0),g=lerp(o.g0||8,o.g1||30,u),hw=wf(u),n=o.n||3;
    for(let k=0;k<n;k++){const tt=(o.t||0)*(.8+.6*h1(s+i*3+k));const a=vn(tt+k*11+i*.7,s+i*5+k),l=hw*(.45+.8*Math.abs(vn(tt*.9+i,s+77+k+i)))*1.1;if(vn(tt*1.3,s+200+i*9+k)>(o.gapAt??.35))continue;
      dash(cx+a*hw*.75,y+vn(i+k,s)*g*.3,l,lerp(o.w0||4,o.w1||15,u),col,0)}y+=g;i++}}
function island(x,y,w,h,seed,col,o={}){const P=[[x-w/2,y+3,1]],n=o.n||7;for(let i=1;i<n;i++){const u=i/n,e=Math.pow(Math.sin(Math.PI*Math.pow(u,o.sk||1)),o.pw||1.1);P.push([x-w/2+w*u,y-h*e*(.82+.32*vn(i*1.3,seed))])}P.push([x+w/2,y+3,1]);
  const Q=fill(P,col,{seed,amp:o.amp??2});clip(Q,()=>{if(o.tex)scrib(x-w/2,y-h,w,h*1.1,o.ta??1.1,o.tex,{seed,gap:o.tg||14,d:o.td??.3});if(o.lit)rim(Q,o.lit,o.lw||18,o.dir||[.8,-.5],{seed,th:.1})});if(o.ink)outline(Q,o.ink,{seed});return Q}
// clipped pine cloud (niwaki pad)
function pad(cx,cy,w,h,seed,o={}){const P=[],n=Math.max(7,Math.round(w/38)),sw=o.sway||0;for(let i=0;i<=n;i++){const a=Math.PI*(1-i/n);P.push([cx+Math.cos(a)*w/2*(1+.05*vn(i,seed))+sw*Math.sin(a),cy-Math.pow(Math.sin(a),.75)*h*(.88+.25*vn(i*1.7,seed+1)),i==0||i==n?0:0])}
  const m=Math.max(3,Math.round(n*.6));for(let i=1;i<m;i++)P.push([cx+w/2-w*i/m,cy+h*(.16+.1*vn(i*2,seed+3))]);
  const Q=fill(P,o.col||C.NIGHT,{seed,amp:o.amp??3});const r=rng(seed*7+3),N=Math.round(w*h/(o.dn||260)),L=o.nl||22;
  const ticks=[];for(let i=0;i<N;i++){const u=r()*2-1,v=Math.pow(r(),.8),top=Math.sqrt(Math.max(0,1-u*u));ticks.push([cx+u*w*.49,cy-h*top*.98*(1-v)+h*.1*v,u,v,r(),r()])}
  ticks.sort((a,b)=>b[3]-a[3]);for(const k of ticks){const ang=-Math.PI/2+k[2]*.9+(k[4]-.5)*.8,li=clamp(1-k[3]*1.5+k[2]*(o.ld??.3)),c=li>.55?(o.lit||C.SAGE):(k[5]<.5?(o.mid||C.MOSS):(o.dk||C.INK));
    const jx=vn(k[4]*99,BOIL+5)*.05;ctx.save();ctx.translate(k[0]+sw*(1-k[3]),k[1]);ctx.rotate(ang+jx);const l=L*(.6+.7*k[4]);ctx.beginPath();ctx.moveTo(0,-1.1);ctx.lineTo(l,0);ctx.lineTo(0,1.3);ctx.fillStyle=c;ctx.fill();ctx.restore()}
  return Q}
function limb(P,w0,w1,col,o={}){const Q=smooth(P,false,8),N=normals(Q,false),n=Q.length,L=N[n-1][2],A=[],B=[],sd=o.seed||1;
  for(let i=0;i<n;i++){const u=N[i][2]/L,w=lerp(w0,w1,u)/2*(1+(o.kn??0)*vn(N[i][2]/40,sd));A.push([Q[i][0]+N[i][0]*w,Q[i][1]+N[i][1]*w]);B.push([Q[i][0]-N[i][0]*w,Q[i][1]-N[i][1]*w])}
  const cap=(i,s,w)=>{const out=[];if(o.flat||Math.max(w0,w1)<18)return out;const nx=N[i][0]*s,ny=N[i][1]*s;for(let k=1;k<10;k++){const a=k/10*Math.PI;out.push([Q[i][0]+(nx*Math.cos(a)-ny*Math.sin(a))*w,Q[i][1]+(ny*Math.cos(a)+nx*Math.sin(a))*w])}return out};
  const body=A.concat(cap(n-1,1,w1/2),B.reverse()),c0=cap(0,-1,w0/2),R=rough(body.concat(c0),o.amp??1.8,sd);
  trace(R);ctx.fillStyle=col;ctx.fill();if(o.in)clip(R,()=>o.in(R));if(o.rim)rim(R,o.rim[0],o.rim[1],o.rim[2],{seed:sd+3,th:o.rim[3]});
  if(o.ink!==0){if(o.open)inkQ(R.slice(3,body.length-3),o.ink||4.5,{seed:sd+2,col:o.ic,t0:.05,t1:.05});else outline(R,o.ink||4.5,{seed:sd+2,col:o.ic})}return R}
function tree(x,y,s,seed,pads,trunk,o={}){at(x,y,s,()=>{limb(trunk,o.tw||34,o.tw1||12,o.tc||C.DARK,{seed,kn:.35,ink:3.5,rim:[o.tl||C.RUST,9,o.dir||[.9,-.2]],amp:3});
    pads.forEach((p,i)=>{if(p[4])limb([p[4],[(p[4][0]+p[0])/2,(p[4][1]+p[1])/2+14],[p[0],p[1]+4]],13,7,o.tc||C.DARK,{seed:seed+i,ink:0,kn:.3})});
    pads.forEach((p,i)=>pad(p[0],p[1],p[2],p[3],seed*10+i,{col:o.col,lit:o.lit,mid:o.mid,nl:o.nl,ld:o.ld,dn:o.dn,sway:(o.sway||0)*(1+.3*i)}))})}
let GR=[],MOT;
function initGrain(){for(let g=0;g<4;g++){const c=document.createElement('canvas');c.width=c.height=640;const x=c.getContext('2d'),im=x.createImageData(640,640),r=rng(900+g);for(let i=0;i<640*640;i++){const v=(r()+r()+r())/3-.5,d=v>0;im.data[i*4]=d?250:8;im.data[i*4+1]=d?246:10;im.data[i*4+2]=d?205:4;im.data[i*4+3]=Math.min(255,Math.abs(v)*(d?92:150))}x.putImageData(im,0,0);GR.push(c)}
  MOT=document.createElement('canvas');MOT.width=480;MOT.height=270;const x=MOT.getContext('2d'),im=x.createImageData(480,270);const r=rng(77);const g=[];for(let s of [90,38,15]){const w=Math.ceil(480/s)+2;g.push([s,w,Array.from({length:w*(Math.ceil(270/s)+2)},()=>r())])}
  for(let j=0;j<270;j++)for(let i=0;i<480;i++){let v=0;g.forEach(([s,w,a],k)=>{const X=i/s,Y=j/s,a0=Math.floor(X),b0=Math.floor(Y),fx=io(X-a0),fy=io(Y-b0);v+=[.5,.3,.3][k]*(lerp(lerp(a[b0*w+a0],a[b0*w+a0+1],fx),lerp(a[(b0+1)*w+a0],a[(b0+1)*w+a0+1],fx),fy)-.5)});const q=(j*480+i)*4;im.data[q]=im.data[q+1]=im.data[q+2]=v>0?255:0;im.data[q+3]=Math.abs(v)*34}x.putImageData(im,0,0)}
function grain(k=1){ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=k;ctx.drawImage(MOT,0,0,W,H);const p=ctx.createPattern(GR[BOIL%4],'repeat');ctx.fillStyle=p;ctx.fillRect(0,0,W,H);ctx.restore()}
