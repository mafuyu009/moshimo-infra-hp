export const VS = `out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;

const COMMON = `
precision highp float; precision highp sampler3D;
in vec2 vUv; out vec4 o;
uniform vec3 uCam,uR,uU,uF,uSun,uSunL,uI; uniform float uTan,uAsp,uT,uDustA,uDustT,uCore,uVeil,uVeilA;
uniform sampler3D uN3; uniform mat3 uRot;
#define PI 3.14159265
vec2 sph(vec3 p,vec3 d,float r){ float b=dot(p,d),c=dot(p,p)-r*r,h=b*b-c; if(h<0.) return vec2(1e9,-1e9); h=sqrt(h); return vec2(-b-h,-b+h); }
vec3 ray(vec2 uv){ vec2 q=(uv*2.-1.)*uTan*vec2(uAsp,1.); return normalize(uF+q.x*uR+q.y*uU); }
float h1(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
void frame(out vec3 a,out vec3 b){ a=normalize(cross(vec3(0,1,0),uI)); b=cross(uI,a); }
`;

// Half-resolution volume: the impact cloud, premultiplied colour + alpha.
export const DUST = COMMON + `
uniform float uDis,uStr;
float dens(vec3 p,vec3 a,vec3 b,out float q,out float hot){
  float r=length(p); vec3 n=p/r; float h=(r-1.);
  float x=dot(n,a),y=dot(n,b); float ang=atan(length(vec2(x,y)),dot(n,uI)); vec2 dir=vec2(x,y)/max(1e-5,length(vec2(x,y)));
  q=ang/uDustA; float H=(.030+.055*min(uDustA,.34))*(1.-.80*uDis); ang/=uStr;
  float roll=uDustT*.055;
  vec3 c=vec3(dir*ang*(ang+.10)/(ang+roll+.10),h*1.1-roll*.35);
  float n1=texture(uN3,c*3.1).r, n2=texture(uN3,c*8.3+.37).r, n3=texture(uN3,c*19.+.11).g;
  float ns=n1*.52+n2*.31+n3*.17;
  float big=texture(uN3,c*1.15+.6).g; float edge=q+(.5-ns)*mix(.46,1.1,uDis)+(.5-big)*1.5*uDis;
  float top=H*(.30+.95*smoothstep(.12,.62,q)*(1.-smoothstep(.62,1.02,edge)))*(1.-smoothstep(.93,1.04,edge));
  top*=.42+1.05*ns;
  hot=exp(-pow(ang/(min(uDustA,.34)*.30),2.))*(.35+1.1*ns);
  float d=smoothstep(0.,.0085+.02*uDustA,top-h)*smoothstep(-.004,.002,h);
  d*=mix(1.,smoothstep(.22,.62,ns),.62); d*=smoothstep(uDis*.95-.30,uDis*.95+.06,ns+.10*(big-.5))*(1.-uDis*uDis);
  return d;
}
void main(){
  vec3 d=ray(vUv); o=vec4(0); if(uDustA<=.0) return;
  float Ht=1.+.050+.08*min(uDustA,.34); vec2 s=sph(uCam,d,Ht); if(s.y<0.) return; vec2 g=sph(uCam,d,1.0);
  float t0=max(s.x,0.),t1=g.x>0.&&g.x<1e8?g.x:s.y;
  // cone bound around the impact point
  vec3 m=normalize(uCam+d*mix(t0,t1,.5)),m0=normalize(uCam+d*t0),m1=normalize(uCam+d*t1); float ca=cos(min(3.1,uDustA*1.32+.02));
  if(max(dot(m,uI),max(dot(m0,uI),dot(m1,uI)))<ca) return;
  vec3 a,b; frame(a,b); const int N=44; float dt=(t1-t0)/float(N); float T=1.; vec3 L=vec3(0);
  float j=h1(vec3(gl_FragCoord.xy,3.)); float k=26./(.03+.055*uDustA)*.055;
  k=95.;
  for(int i=0;i<N;i++){ vec3 p=uCam+d*(t0+dt*(float(i)+j)); float q,hot; float e=dens(p,a,b,q,hot);
    if(e>.01){ float q2,h2,od=0.; float ls=.006+.012*uDustA; for(int l=1;l<=3;l++) od+=dens(p+uSunL*ls*float(l)*1.3,a,b,q2,h2);
      float sh=exp(-od*1.25)*.92+exp(-od*.35)*.22; float mu=max(0.,dot(normalize(p),uSunL));
      float hgt=clamp((length(p)-1.)/(.03+.055*uDustA),0.,1.);
      vec3 col=mix(vec3(.80,.72,.74),vec3(.40,.29,.22),uVeilA)*(sh*.62*smoothstep(0.,.35,mu)+mix(.02,.11,hgt)*vec3(.62,.80,1.12));
      float gl=uCore*hot; vec3 fire=mix(vec3(1.,.09,.008),vec3(1.,.40,.09),smoothstep(.25,1.15,hot))*gl*3.4;
      col=mix(col,col*.12,smoothstep(.0,.55,hot)*min(1.,uCore))+fire+vec3(1.,.20,.05)*uCore*.20*exp(-pow(q*uDustA/(min(uDustA,.34)*.60),2.));
      float al=1.-exp(-e*dt*k); L+=T*al*col; T*=1.-al; if(T<.015) break; } }
  o=vec4(L,1.-T);
}`;

export const SPACE = COMMON + `
uniform sampler2D uDay,uNight,uCloud,uDust; uniform float uStars,uLights,uHaze,uSunI,uSunSize,uStreak,uPix,uShock,uExp; uniform vec3 uBolA,uBolB,uWx; uniform float uBol,uShear,uEmb,uDis;
const float H=.0062,HM=.0026,RT=1.045;
vec2 ll(vec3 n){ return vec2(atan(-n.z,n.x)/(2.*PI)+.5, asin(clamp(n.y,-1.,1.))/PI+.5); }
float chap(float X,float h,float c){ float k=sqrt(X+h); if(c>=0.) return k/(k*c+1.)*exp(-h); float x0=sqrt(max(0.,1.-c*c))*(X+h); return 2.*sqrt(x0)*exp(min(20.,X-x0))-k/(1.-k*c)*exp(-h); }
vec3 bR(){ return vec3(.050,.122,.300)/H; } vec3 bM(){ return vec3(.030)/HM; }
vec3 tl(vec3 p,vec3 s){ float r=length(p),c=dot(p,s)/r; float a=chap(1./H,(r-1.)/H,c)*H,b=chap(1./HM,(r-1.)/HM,c)*HM; return exp(-min(vec3(60.),bR()*a+bM()*1.1*b)); }
float stars(vec3 d){ float s=0.; for(int k=0;k<3;k++){ float f=70.+60.*float(k); vec3 p=d*f; if(uStreak>0.) p=vec3(p.x,p.y,p.z); vec3 i=floor(p),u=fract(p)-.5; float r=h1(i+float(k)*17.); if(r>.972){ vec3 c=vec3(h1(i+1.),h1(i+2.),h1(i+3.))-.5; float w=length(u-c*.6); float m=(r-.972)/.028; s+=(.12+1.9*pow(m,5.))*smoothstep(.10,.0,w); } } return s; }
vec3 ry(vec3 v,float a){ float c=cos(a),s=sin(a); return vec3(c*v.x+s*v.z,v.y,c*v.z-s*v.x); }
// weather: cross-fades from one sky to the next, so no cloud outlives the time lapse
float cl(vec3 n,float lod){ float a=textureLod(uCloud,ll(ry(n,uWx.x)),lod).r; return uWx.z<=0.?a:mix(a,textureLod(uCloud,ll(ry(n,uWx.y)),lod).r,uWx.z); }
void main(){
  vec3 d=ray(vUv),col=vec3(0); vec2 g=sph(uCam,d,1.),A=sph(uCam,d,RT); bool hit=g.x>0.&&g.x<1e8;
  vec4 du=texture(uDust,vUv);
  float veil=0.;
  if(hit){
    vec3 p=uCam+d*g.x,n=normalize(p),m=uRot*n; float mu=dot(n,uSunL),nv=max(.12,-dot(n,d)); float foot=g.x*uPix/nv; float ltx=log2(max(1.,foot*4096./(2.*PI)))*.85, lcl=log2(max(1.,foot*8192./(2.*PI)))*.85;
    vec3 a,b; frame(a,b); float ang=acos(clamp(dot(n,uI),-1.,1.));
    vec3 alb=textureLod(uDay,ll(m),ltx).rgb; float lum=dot(alb,vec3(.3,.6,.1)); float water=smoothstep(.012,.045,alb.b-alb.r*.9)*smoothstep(.22,.06,lum);
    alb=mix(alb,alb*vec3(.55,.75,1.),water*.6)*1.35; alb*=.82+.36*texture(uN3,m*9.).r;
    vec3 sm=uRot*uSunL;
    float dn=texture(uN3,m*11.).r*.45+texture(uN3,m*31.).g*.33+texture(uN3,m*67.).g*.22;
    float ring=0.,clear=1.; if(uShock>0.){ float rw=.008+.012*uShock,rx=ang-uShock+(dn-.5)*.020; ring=exp(-pow(rx/(rx>0.?rw*.45:rw*1.9),2.)); clear=mix(1.,smoothstep(-.25,.02,ang-uShock),.55); }
    float c0=cl(m,lcl); float c=smoothstep(.62*dn,1.02,c0*1.10)*clear; c=max(c,ring*smoothstep(.12,.75,dn)*.85*smoothstep(1.05,.15,uShock));
    vec3 ts=normalize(sm-m*dot(sm,m)); float cs=smoothstep(.2,1.,cl(normalize(m+ts*.0045),lcl+.5)); float relief=clamp(1.+(c0-cl(normalize(m+ts*.0028),lcl))*2.6,.35,1.7);
    float day=smoothstep(-.04,.22,mu); vec3 sunT=tl(p*1.002,uSunL);
    vec3 E=uSunI*sunT*max(0.,mu); vec3 amb=vec3(.045,.085,.16)*uSunI*.30*smoothstep(-.12,.5,mu);
    vec3 hv=normalize(uSunL-d); float sp=pow(max(0.,dot(n,hv)),90.)*.35+pow(max(0.,dot(n,hv)),14.)*.05;
    vec3 s=alb*(E*(1.-.62*cs)+amb)/PI*1.9+water*sp*E*.32*(1.-c);
    vec3 cc=vec3(.95)*(E*relief*.44+amb*1.25+vec3(.0012,.0018,.003)*uSunI);
    // cast shadow of the impact cloud
    if(uDustA>0.){ vec3 sp2=normalize(n+uSunL*.05); float a2=acos(clamp(dot(sp2,uI),-1.,1.))/uDustA; float shd=1.-.75*smoothstep(1.12,.78,a2)*(1.-uDis); s*=shd; cc*=mix(1.,shd,.8); vec3 gl=vec3(1.,.30,.07)*uCore*.55*exp(-pow(ang/(min(uDustA,.34)*1.35),2.)); s+=gl*(.25+alb); cc+=gl*.55; }
    vec3 nl=textureLod(uNight,ll(m),max(0.,ltx-.9)).rgb; float city=max(0.,dot(nl,vec3(.45,.4,.15))-.016); float ng=smoothstep(.10,-.10,mu);
    s+=vec3(1.,.63,.28)*pow(city,1.05)*34.*uLights*ng*(1.-.75*c); s+=vec3(.006,.011,.022)*ng*(.4+alb*3.)*uLights;
    vec3 sf=mix(s,cc,clamp(c*.94,0.,1.));
    if(uVeilA>0.){ float la=asin(clamp(m.y,-1.,1.)); vec3 w=ry(m,uShear*(.55*sin(la*4.+.6)+.50*cos(la*2.))); vec3 st=mix(vec3(1.),vec3(.80,1.55,.80),smoothstep(0.,1.1,uShear)); w+=.05*(vec3(texture(uN3,m*1.3+uShear*.11).r,texture(uN3,m*1.3+.4-uShear*.09).r,texture(uN3,m*1.3+.7).r)-.5);
      float v2=texture(uN3,w*st*1.5+vec3(uShear*.10)).r,v3=texture(uN3,w*st*4.7-vec3(uShear*.17)).r,v4=texture(uN3,w*st*13.).g; float vn=v2*.34+v3*.24+v4*.14+.28*textureLod(uCloud,ll(normalize(w+.04*v2)),lcl+1.6).r;
      // arrives as a front racing out from the impact; leaves by thinning unevenly
      float go=smoothstep(0.,.62,uVeilA-.38*(1.-vn)); veil=min(go,uVeilA*1.25)*smoothstep(uVeil+.22,uVeil-.45,ang-(vn-.5)*1.3);
      vec3 vc=vec3(.170,.128,.104)*(.10+2.3*vn*vn)*(uSunI*max(0.,mu+.05)*.42); // firestorms seen only as a dull glow through the dust, over land
      vec3 dl=textureLod(uDay,ll(m),5.5).rgb; float ld=smoothstep(.016,-.012,dl.b-dl.r*.9); float fr=texture(uN3,m*2.3+.2).r*.75+texture(uN3,m*9.).g*.25; vc+=vec3(.55,.075,.010)*pow(smoothstep(.38,.85,fr),1.5)*ld*uEmb*.55*(1.3-1.5*vn);
      sf=mix(sf,vc,veil*.97); }
    col=sf;
  } else {
    col=stars(d)*uStars*vec3(.86,.92,1.);
    float sd=acos(clamp(dot(d,uSun),-1.,1.)); col+=vec3(1.,.93,.84)*(smoothstep(uSunSize*1.25,uSunSize*.8,sd)*45.+.9*exp(-sd/(uSunSize*2.6))+.0045/(sd*6.+.03));
  }
  col=col*(1.-du.a)+du.rgb;
  if(A.y>0.&&A.x<1e8){ float t0=max(0.,A.x),t1=hit?g.x:A.y; const int N=16; float dt=(t1-t0)/float(N); vec3 tv=vec3(0),R=vec3(0),M=vec3(0); float j=.5;
    for(int i=0;i<N;i++){ vec3 p=uCam+d*(t0+dt*(float(i)+j)); float h=length(p)-1.; float a=exp(-h/H)*dt,b=exp(-h/HM)*dt; vec3 od=tv+.5*(bR()*a+bM()*1.1*b); vec3 T=exp(-od)*tl(p,uSunL); R+=T*a; M+=T*b; tv+=bR()*a+bM()*1.1*b; }
    float mu=dot(d,uSunL),pr=.0597*(1.+mu*mu),gg=.78,pm=.0796*(1.-gg*gg)/pow(1.+gg*gg-2.*gg*mu,1.5);
    vec3 ins=uSunI*2.6*uHaze*(R*bR()*pr+M*bM()*pm*.8);
    float vv=hit?veil:uVeilA*smoothstep(.4,2.2,uVeil); float li=dot(ins,vec3(.3,.4,.3)); ins=mix(ins,li*vec3(1.05,.62,.36)*.75,vv*.92);
    col=col*exp(-tv*mix(1.,.55,uVeilA))+ins; }
  // bolide: hot head and a tapering plasma wake, drawn on the image plane
  if(uBol>0.){ vec2 q=vUv*2.-1.; q.x*=uAsp; vec2 pa=q-uBolB.xy,ba=uBolA.xy-uBolB.xy; float L=length(ba); vec2 u=ba/L,w=vec2(-u.y,u.x); float x=dot(pa,u),y=dot(pa,w); float k=clamp(x/L,0.,1.); float R=uBolB.z;
    float nz=texture(uN3,vec3(x*1.3-uT*5.,y*7.,uT*.7)).r-.5; float wd=R*(1.+k*2.4)*(1.+nz*.5*k); y+=nz*R*1.3*k;
    float core=exp(-pow(y/(wd*.45),2.))*smoothstep(-R*.8,0.,x)*pow(1.-k,2.6), halo=exp(-abs(y)/(wd*2.2))*smoothstep(-R*3.,R,x)*pow(1.-k,1.7); float hd=exp(-dot(pa,pa)/(R*R*1.1)),hh=R*R/(dot(pa,pa)+R*R*.6);
    col+=uBol*(core*vec3(5.,2.3,.9)+halo*vec3(.75,.20,.05)+hd*vec3(16.,12.,9.)+hh*vec3(.34,.13,.05)); }
  o=vec4(col*uExp,1.);
}`;

export const FINAL = `
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D tDiffuse; uniform vec3 uSunS; uniform float uAsp,uFlash,uCA,uSeed,uFade; uniform vec3 uStreakC;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){
  vec2 c=vUv-.5; vec2 k=c*dot(c,c)*uCA; vec3 col=vec3(texture(tDiffuse,vUv+k).r,texture(tDiffuse,vUv).g,texture(tDiffuse,vUv-k).b);
  vec2 q=vec2((vUv.x-uSunS.x)*uAsp,vUv.y-uSunS.y); float v=uSunS.z;
  col+=v*uStreakC*(.55*exp(-abs(q.y)*340.)*exp(-abs(q.x)*2.6)+.10*exp(-abs(q.y)*70.)*exp(-abs(q.x)*4.));
  float an=atan(q.y,q.x),r=length(q); col+=v*vec3(1.,.92,.82)*.10*pow(.5+.5*sin(an*7.+.6)*sin(an*11.-1.),6.)*exp(-r*7.);
  vec2 g1=vec2(.5)-(uSunS.xy-.5)*.55,g2=vec2(.5)-(uSunS.xy-.5)*1.15; vec2 a=(vUv-g1)*vec2(uAsp,1.),b=(vUv-g2)*vec2(uAsp,1.);
  col+=v*(vec3(.05,.11,.13)*.07*smoothstep(.055,.045,length(a))+vec3(.16,.07,.04)*.05*smoothstep(.10,.085,length(b))*smoothstep(.04,.10,length(b)));
  col=mix(col,vec3(9.,8.6,8.2),uFlash*uFlash)+col*uFlash*4.;
  col*=1.-.42*smoothstep(.30,.78,length(c*vec2(.92,.80)));
  col=aces(col*.92); col=pow(col,vec3(1./2.2)); col=mix(col,col*col*(3.-2.*col),.22);
  float gr=(h(gl_FragCoord.xy+uSeed*vec2(37.,17.))+h(gl_FragCoord.xy*1.7+uSeed*vec2(11.,53.))-1.); col+=gr*.030*(1.-.55*dot(col,vec3(.33)));
  o=vec4(col*uFade,1.);
}`;
