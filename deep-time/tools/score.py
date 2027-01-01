"""Score, effects and mixes, all synthesized. Usage: score.py  (run in deep-time/)"""
import numpy as np, soundfile as sf, pyloudnorm as pl
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
SR=48000; D=10.0; N=int(SR*D); rng=np.random.default_rng(66); tt=np.arange(N)/SR
def bus(): return np.zeros((N,2))
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR); x=np.asarray(x); x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414 if x.ndim==1 else x
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); b[i:i+n]+=x[:n]*g
def flt(x,f,k='low',o=2): return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x,axis=0)
def ns(d,ch=2): return rng.normal(size=(int(d*SR),ch))
def T(d): return np.arange(int(d*SR))/SR
def sweep(x,f0,f1,q=.9,p=1.):   # state-variable band-pass with a moving centre
    n=len(x); f=f0*(f1/f0)**(np.linspace(0,1,n)**p); out=np.zeros_like(x); B=1024
    for s in range(0,n,B//2):
        w=np.hanning(B)[:min(B,n-s),None]; seg=x[max(0,s-2048):s+B]; c=f[min(n-1,s+B//2)]; y=flt(seg,[max(20,c*(1-q*.5)),min(SR*.45,c*(1+q*.5))],'band',1)[-(min(B,n-s)):] if s+B<=n else flt(seg,[max(20,c*(1-q*.5)),min(SR*.45,c*(1+q*.5))],'band',1)[-(n-s):]
        out[s:s+len(y)]+=y*w[:len(y)]
    return out
ir=ns(3.2)*np.exp(-T(3.2)*2.1)[:,None]; ir=flt(ir,[180,5200],'band',1); ir/=np.sqrt((ir**2).sum(0))
def verb(x,m): return x+m*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in range(2)],1)
def env(pts): return np.interp(tt,[p[0] for p in pts],[p[1] for p in pts])[:,None]
hit=5.2
mus=bus(); fx=bus()
def pad(fr,det=.004,h=6,br=.6):
    o=np.zeros((N,2))
    for c in range(2):
        for v in range(3):
            f=fr*(1+det*(v-1)+.0011*(c*2-1)); ph=rng.random()*6.28
            for k in range(1,h+1): o[:,c]+=np.sin(2*np.pi*f*k*tt+ph*k+.25*np.sin(2*np.pi*(.11+.03*v)*tt+c))*br**(k-1)/k
    return o/3
# D minor weight before the hit, F major light after it
low=pad(36.71,h=9,br=.8)+.7*pad(73.42,h=6)+.35*pad(110,h=4)
mus+=low*env([(0,.55),(.05,.7),(2.8,.75),(5.0,1.0),(5.12,0),(5.2,0),(5.6,.55),(7.6,.5),(8.4,.0),(10,0)])*.20
mus+=(pad(293.66,h=3)*.5+pad(349.23,h=3)*.4)*env([(0,.10),(2.9,.30),(5.0,.8),(5.12,0),(10,0)])*.055
mus+=(pad(58.27,h=7)+pad(116.54,h=5)*.6+pad(174.61,h=4)*.4)*env([(5.3,0),(6.2,.6),(7.7,.5),(8.4,0),(10,0)])*.12
br=pad(87.31,h=6)*.8+pad(130.81,h=5)*.6+pad(220,h=4)*.5+pad(349.23,h=4)*.42+pad(523.25,h=3)*.22+pad(659.26,h=2)*.12
mus+=br*env([(7.8,0),(9.1,.9),(9.5,1),(9.86,.75),(10,0)])*.115
# ticking pulse that speeds up as the numbers roll
def tick(f,d=.05): return np.sin(2*np.pi*f*T(d))*np.exp(-T(d)*90)+.25*rng.normal(size=int(d*SR))*np.exp(-T(d)*260)
oo=lambda k,p:1-(1-np.clip(k,0,1))**p; tm=np.linspace(0,1.75,8000); v=1+65*oo(tm/1.75,2.6)
for q in range(3,67,3): put(fx,tick(1900),tm[np.searchsorted(v,q)] if q<=66 and np.searchsorted(v,q)<8000 else 1.75,.055,rng.uniform(-.4,.4))
ts=np.linspace(8.30,9.12,8000); k=(ts-8.30)/.82; v=66*(1-k*k*(3-2*k))
for q in range(64,0,-3): put(fx,tick(2300),ts[np.searchsorted(-v,-q)],.050,rng.uniform(-.4,.4))
def boom(f0,f1,d,dec,drive=2.):
    t=T(d); f=f1+(f0-f1)*np.exp(-t*9); return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec)*drive)
# opening: sub drop + rock scrape rumble
put(fx,boom(90,34,2.6,1.7),0,.42); put(fx,flt(ns(2.9),[45,420],'band')*np.interp(T(2.9),[0,.05,.8,2.9],[0,1,.55,.35])[:,None],0,.16)
# rock passes the camera at the cut
w=sweep(ns(1.3),900,140,1.1)*(np.interp(T(1.3),[0,.42,1.3],[0,1,0])**1.6)[:,None]; put(fx,w,2.52,.75); put(fx,boom(70,38,1.4,3),2.9,.38)
# ignition and fall: rising roar, crackle, then a hole
r=2.12-.60; x=sweep(ns(1.72),160,2600,1.2,1.4)*(T(1.72)/1.72)[:,None]**2.0; put(fx,x,3.38,1.05); put(fx,flt(ns(1.72),[40,150],'band')*(T(1.72)/1.72)[:,None]**1.7,3.38,.9)
c=(rng.random((int(1.5*SR),2))>.9988)*rng.normal(size=(int(1.5*SR),2)); put(fx,flt(c,[900,7000],'band')*(T(1.5)/1.5)[:,None],3.6,1.6)
gate=np.ones((N,1)); a,b=int(5.09*SR),int(hit*SR); gate[a-400:a,0]=np.linspace(1,.03,400); gate[a:b]=.03; fx*=gate; mus*=gate
# impact
put(fx,boom(150,27,4.2,.95,3.2),hit,.95); put(fx,boom(62,24,3.5,1.1,2),hit+.04,.5)
cr=ns(3.6); cr=flt(cr,[30,7000],'band',1)*(.9*np.exp(-T(3.6)*7)+.32*np.exp(-T(3.6)*1.35))[:,None]; put(fx,np.tanh(cr*1.3),hit,.42)
put(fx,sweep(ns(2.6),1800,90,1.3,.6)*np.exp(-T(2.6)*1.5)[:,None],hit+.10,.7)
put(fx,flt(ns(2.6),[25,110],'band')*np.interp(T(2.6),[0,.3,1.6,2.6],[0,1,.7,0])[:,None],hit+.4,1.1)
# air of the spin, bell on TODAY
put(fx,sweep(ns(1.5),260,1700,.9)*(np.sin(np.pi*T(1.5)/1.5)**2)[:,None],7.85,.34)
for f,g,dl in [(523.25,.5,0),(783.99,.35,.012),(1046.5,.28,.02),(1567.98,.12,.03)]: put(fx,np.sin(2*np.pi*f*T(.9))*np.exp(-T(.9)*3.2)*np.minimum(1,T(.9)*300),9.14+dl,.10*g*2,.15)
bed=verb(mus,.35)+verb(fx,.22); bed=flt(bed,26,'high')
# narration
VO={'a':.22,'b':2.98,'c':6.05,'d':8.24}; vo=bus(); times={}
for key,t in VO.items():
    x,sr=sf.read(f'audio/vo/bm_george_{key}.wav'); x=resample_poly(x,SR,sr); x=flt(x,85,'high'); x=x+.30*flt(x,180,'low'); x=np.tanh(x*1.6)/1.6; put(vo,x,t); times[key]=(t,round(t+len(x)/SR,3))
print(times); vo=vo+.10*(verb(vo,1)-vo)
e=np.abs(vo).max(1); duck=np.maximum.reduceat(e,np.arange(0,N,480)); duck=np.interp(np.arange(N),np.arange(len(duck))*480,np.convolve(np.minimum(1,duck*12),np.hanning(31)/np.hanning(31).sum(),'same'))[:,None]
def master(x,name,lufs=-14.,pk=.84):
    m=pl.Meter(SR); f=np.ones((N,1)); f[-int(.10*SR):,0]=np.linspace(1,0,int(.10*SR)); f[:1440,0]=np.linspace(0,1,1440)**2; x=x*f
    for _ in range(6):
        x=x*10**((lufs-m.integrated_loudness(x))/20)
        tpk=np.abs(resample_poly(x,4,1,axis=0)).max(1).reshape(-1,4).max(1); g=np.minimum(1,pk/np.maximum(1e-9,tpk)); w=480; g=np.minimum.accumulate(np.stack([np.roll(g,-s) for s in range(0,w,24)]),0)[-1]; k=np.hanning(1200); g=np.minimum(g,fftconvolve(np.pad(g,(600,600),'edge'),k/k.sum(),'same')[600:-600]); x=np.clip(x*g[:,None],-pk,pk)
    sf.write(name,x,SR,subtype='PCM_24'); up=resample_poly(x,4,1,axis=0); print(name,'LUFS %.1f'%m.integrated_loudness(x),'TP %.1f dB'%(20*np.log10(np.abs(up).max())))
master(bed.copy(),'audio/mix_nonverbal.wav',pk=.76); nv=pl.Meter(SR); vo*=10**((-15.5-nv.integrated_loudness(vo))/20); b2=bed*10**((-17-nv.integrated_loudness(bed))/20)
sf.write('audio/vo.wav',vo,SR,subtype='PCM_24'); master(b2*(1-.62*duck)+vo,'audio/mix_english.wav')
