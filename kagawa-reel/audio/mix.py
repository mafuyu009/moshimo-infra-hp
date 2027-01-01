import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
SR=48000;B=.7;D=63*B;n=int(SR*(D+.02));rs=np.random.RandomState(4)
def bp(x,lo,hi,o=2):
    if lo is None: s=butter(o,hi,'low',fs=SR,output='sos')
    elif hi is None: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    return sosfilt(s,x)
T=lambda d:np.arange(int(d*SR))/SR
def put(bus,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0 or i>=n: return
    x=x[:n-i]; l=np.cos((pan+1)*np.pi/4);r=np.sin((pan+1)*np.pi/4)
    if x.ndim==1: bus[i:i+len(x),0]+=x*g*l*1.3;bus[i:i+len(x),1]+=x*g*r*1.3
    else: bus[i:i+len(x)]+=x*g
f0=lambda m:440*2**((m-69)/12)
def ep(m,d,v=1):   # soft electric piano
    t=T(d+1.2);f=f0(m);e=np.exp(-t*(1.1+f/900));mod=np.exp(-t*5)*1.5*v+.18
    x=np.sin(2*np.pi*f*t+mod*np.sin(2*np.pi*f*t))+.25*np.sin(2*np.pi*2*f*t)*np.exp(-t*3)+.06*np.sin(2*np.pi*f*14*t)*np.exp(-t*28)
    x*=e*(1-np.exp(-t*350));r=np.clip((d+1.2-t)/1.0,0,1);return x*r*v*(1+.12*np.sin(2*np.pi*4.6*t))
def koto(m,v=1,d=2.6):  # plucked string (Karplus-Strong), bright then mellow
    f=f0(m);N=int(SR/f);ln=int(d*SR);e=rs.uniform(-1,1,N);e=np.convolve(e,np.ones(4)/4,'same');y=np.zeros(ln);y[:N]=e
    for k in range(N,ln,N):
        p=y[k-N:k];q=.5*(p+np.concatenate([[y[k-N-1] if k>N else 0],p[:-1]]))*.9965;m2=min(N,ln-k);y[k:k+m2]=q[:m2]
    t=T(d)[:ln];return bp(y*np.exp(-t*1.1),160,7000)*v
def bass(m,d,v=1):
    t=T(d+.15);f=f0(m);x=np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*4)+.16*np.sin(6*np.pi*f*t)*np.exp(-t*7)
    x+=bp(rs.randn(len(t)),300,1400)*np.exp(-t*70)*.25;return x*(1-np.exp(-t*160))*np.exp(-t*1.3)*np.clip((d+.15-t)/.12,0,1)*v
def brush(v=1,l=.16):
    t=T(l*2);return bp(rs.randn(len(t)),2400,9500)*np.sin(np.pi*np.clip(t/(l*2),0,1))**1.6*np.exp(-t*7)*v
def kick(v=1):
    t=T(.3);return np.sin(2*np.pi*(52*t+9*(1-np.exp(-t*34))))*np.exp(-t*13)*v
def block(f=880,v=1):
    t=T(.25);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.72*t))*np.exp(-t*42)*v
music=np.zeros((n,2));sfx=np.zeros((n,2))
# 63 beats: chords change with the pictures. (start beat, length, root, voicing)
CH=[(0,3,43,[59,62,66,69]),(3,3,40,[59,62,66,67]),      # Gmaj9 - Em9
 (6,3,36,[59,64,67,74]),(9,3,38,[57,60,64,66]),         # Cmaj9 - D13
 (12,5,43,[59,62,66,69]),                               # G
 (17,2.5,36,[64,67,71,74]),(19.5,2.5,38,[60,64,66,69]), # C - D
 (22,5,40,[59,62,66,69]),                               # Em9
 (27,5,33,[55,59,60,64]),                               # Am9  (old house)
 (32,4,36,[59,64,67,71]),(36,4,35,[57,62,66,69]),       # C - Bm7
 (40,3,33,[60,64,67,71]),(43,3,38,[57,60,64,66]),       # Am9 - D
 (46,4,36,[59,62,64,67]),                               # C6/9  (tea)
 (50,5,38,[57,60,62,67]),                               # D7sus
 (55,8,43,[59,62,66,69,74])]                            # home
for b,l,r,v in CH:
    soft=.62 if b in(27,46) else 1
    for k,m in enumerate(v): put(music,ep(m,l*B,.5*soft),b*B+k*.022,.19,(-.5+k*.33))
    if b not in(27,46):
        put(music,bass(r,min(l,2.4)*B),b*B,.42)
        if l>=3: put(music,bass(r+7 if r<40 else r,.9*B,.7),(b+2)*B,.3)
        if l>=5 and b<55: put(music,bass(r+12 if r<38 else r,.9*B,.7),(b+3.5)*B,.28)
    else: put(music,bass(r,l*B,.6),b*B,.34)
# koto line, G major pentatonic: answers in the gaps between the narration lines
ML=[(0,74),(.5,71),(1,67),(5,69),(5.5,71),(9,74),(9.33,76),(9.66,79),(12,79),(12.5,76),(13,74),(16,71),(16.5,74),(17,76),(20.5,79),(21,81),(21.5,83),
 (22,83),(25.5,79),(26,76),(26.5,74),(28.5,64),(30.5,67),(31,69),(32,71),(32.5,74),(33,79),(37.3,76),(39,74),(39.5,71),(40,69),(43,71),(45,74),(45.5,76),
 (46,67),(49,71),(49.5,74),(50,76),(50.5,79),(51,81),(51.5,83),(52,86),(53,83),(54,81),(55,79),(55.25,83),(55.5,86),(59.5,74),(60,79)]
for b,m in ML: put(music,koto(m,1),b*B+rs.uniform(-.006,.006),.21,.25*np.sin(b))
for b in range(6,55):
    if 27<=b<32 or 46<=b<50: continue
    put(music,brush(.9 if b%2 else .55),b*B,.10,.2)
    if b%2==0: put(music,kick(),b*B,.26)
    if b%2 and b>12: put(music,brush(.5,.07),(b+.66)*B,.075,-.25)
# ---- effects
def noise_env(d,lo,hi,env): x=bp(rs.randn(int(d*SR)),lo,hi);return x*env(T(d))
def wave(d=3.4): return noise_env(d,180,2600,lambda t:(np.sin(np.pi*np.clip(t/d,0,1))**2)*(.6+.4*np.sin(t*9)*np.exp(-t)))
def sea(t0,t1,g):
    t=t0
    while t<t1: put(sfx,wave(),t,g*rs.uniform(.7,1.1),rs.uniform(-.6,.6));t+=1.35
sea(-.0,11.4,.085);sea(14.8,18.0,.12)
def engine(d): t=T(d);return (np.sin(2*np.pi*46*t)+.6*np.sin(2*np.pi*69*t+.4)+.3*bp(rs.randn(len(t)),60,240))*(.8+.2*np.sin(2*np.pi*5.8*t))*np.clip(t/.3,0,1)*np.clip((d-t)/.5,0,1)
put(sfx,engine(4.4),4.15,.045)
def horn(d=1.5):
    t=T(d);x=sum(a*np.sin(2*np.pi*146.8*k*t+.2*k) for k,a in((1,1),(2,.5),(3,.35),(4,.15)));x+=.7*sum(a*np.sin(2*np.pi*185*k*t) for k,a in((1,1),(2,.4),(3,.2)));return x*np.clip(t/.12,0,1)*np.clip((d-t)/.5,0,1)
put(sfx,bp(horn(),None,1400),3.15,.05,.2)
def gull(v=1):
    t=T(.34);f=1500+700*np.sin(np.pi*t/.34)-900*t;return np.sin(2*np.pi*np.cumsum(f)/SR+1.2*np.sin(2*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*t/.34)*v
for t,p,g in((.5,.5,.02),(.95,.5,.015),(4.6,-.5,.022),(5.05,-.5,.016),(6.35,-.2,.012),(15.7,.6,.018),(16.15,.6,.012)): put(sfx,gull(),t,g,p)
put(sfx,noise_env(3.3,300,1500,lambda t:np.clip(t/.4,0,1)*np.clip((3.3-t)/.4,0,1)*(.7+.3*np.sin(t*2.3))),11.9,.05)   # wind on the hill
# ---- the cat: soft pads, a purr, and what it plays with
def pad(v=1): t=T(.11);return (bp(rs.randn(len(t)),160,1100)*np.exp(-t*46)+.5*np.sin(2*np.pi*118*t)*np.exp(-t*60))*v
def purr(d): t=T(d);r=24+2.2*np.sin(2*np.pi*.55*t);ph=np.cumsum(r)/SR;e=np.maximum(0,np.sin(2*np.pi*ph))**2.2;return bp(rs.randn(len(t))*e,60,620)*(.62+.38*np.sin(2*np.pi*.62*t-.6))*np.clip(t/.35,0,1)*np.clip((d-t)/.35,0,1)
def drop(f=620,v=1): t=T(.16);return np.sin(2*np.pi*(f*t+f*2.1*t*t))*np.exp(-t*34)*v
def splash(d=.7): return noise_env(d,500,5200,lambda t:np.clip(t/.02,0,1)*np.exp(-t*8))
def chime(v=1): t=T(2.2);return sum(a*np.sin(2*np.pi*f*t+p)*np.exp(-t*q) for f,a,q,p in((2093,1,2.2,0),(3520,.45,3.4,.4),(5610,.2,6,.9)))*v
for k in range(9): put(sfx,pad(),4.25+k*.16,.055,-.25+k*.05)                 # along the handrail
put(sfx,purr(1.9),6.45,.085)                                                  # face to face
for a in(6.72,7.77): put(sfx,noise_env(.45,500,3800,lambda t:np.sin(np.pi*t/.45)**2),a,.05,.3)   # light sweeping past
put(sfx,block(1250,.8),12.52+.52,.06,.35)
for k,(a,g) in enumerate(((13.48,.045),(13.86,.036),(14.2,.028),(14.5,.022))): put(sfx,block(1250+70*k,.7),a,g,.15)     # an olive bouncing down the road
for k in range(18): put(sfx,pad(.8),12.0+k*.17-(k>7)*.02*(k-7),.04,.0)
for k in range(13): put(sfx,noise_env(.11,500,3200,lambda t:np.sin(np.pi*t/.11)**2),15.5+k*.15,.036,-.4+k*.05)          # pads in sand
for a in(15.62,15.98,16.3): put(sfx,block(980,.5),a,.03,.1)
put(sfx,drop(560),24.33,.07,-.35);put(sfx,splash(.5),24.32,.05,-.35);put(sfx,splash(),24.93,.085,-.45);put(sfx,drop(480),24.97,.07,-.45)  # the carp
for k in range(5): put(sfx,noise_env(.2,250,1400,lambda t:np.sin(np.pi*t/.2)**2),25.25+k*.29,.03,.5-k*.1)               # heron's wings
for a in(33.62,33.98): put(sfx,pad(1.2),a,.11,.3)                            # a paw on the sweet
for a,v in((35.15,1),(35.95,.6),(36.75,.8)): put(sfx,chime(v),a,.012,.1)      # wind bell
for k in range(7): put(sfx,noise_env(.3,200,1500,lambda t:np.sin(np.pi*t/.3)**2),35.1+k*.425,.022,.35)                  # a round fan
put(sfx,purr(2.3),35.1,.05)
for k in range(11): put(sfx,pad(.9),38.75+k*.155,.04,-.35+k*.03)              # the last walk
# sliding doors
d=1.5;t=T(d);put(sfx,(bp(rs.randn(len(t)),180,1500)*.8+bp(rs.randn(len(t)),2000,5200)*.16)*np.sin(np.pi*np.clip(t/d,0,1))**.8*(.75+.25*np.sin(2*np.pi*19*t)),19.25,.16)
put(sfx,block(210,1.2),20.72,.26);t=T(3.2);put(sfx,(np.sin(2*np.pi*98*t)+.5*np.sin(2*np.pi*147*t)+.28*np.sin(2*np.pi*294.5*t)*(1+np.sin(2*np.pi*.9*t)))*np.sin(np.pi*t/3.2)**1.3,19.4,.055)
for a in(20.95,21.75): t=T(.5);put(sfx,np.sin(2*np.pi*(900*t+260*t*t*2))*np.exp(-t*16),a,.05,.3)
# garden: evening cicada, water, oar
def higurashi(d=1.7): t=T(d);f=4350+60*np.sin(2*np.pi*13*t);return np.sin(2*np.pi*np.cumsum(f)/SR)*(.5+.5*np.sin(2*np.pi*13*t))**2*np.sin(np.pi*np.clip(t/d,0,1))**.7*np.exp(-t*.5)
for a,p in((22.7,-.7),(24.9,.7),(26.6,-.6),(28.4,.7),(30.6,-.7),(35.4,.6),(37.0,-.5)): put(sfx,higurashi(),a,.0115,p)
for a in(23.1,25.3,27.2,36.1): put(sfx,noise_env(.9,350,2200,lambda t:np.clip(t/.1,0,1)*np.exp(-t*4.2)),a,.07,.1)
def snip(): 
    t=T(.14);x=bp(rs.randn(len(t)),2600,9000)*np.exp(-t*60);x+=.6*np.sin(2*np.pi*3900*t)*np.exp(-t*55)+.35*np.sin(2*np.pi*6100*t)*np.exp(-t*70);return x
for a in(.75,1.55,2.35,3.15): put(sfx,snip()*.6,28+a-.11,.10,.1);put(sfx,snip(),28+a,.17,.1);put(sfx,noise_env(.6,2200,7500,lambda t:np.sin(np.pi*t/.6)*np.exp(-t*4)),28+a+.12,.03,.25)
put(sfx,block(300,1),33.15,.10);put(sfx,block(520,.7),33.17,.06);put(sfx,noise_env(1.6,1200,6000,lambda t:np.sin(np.pi*t/1.6)**2),33.0,.012)   # bowl, steam
# sun opens into the card
t=T(1.0);put(sfx,bp(rs.randn(len(t)),200,3800)*(t/1.0)**2.4*np.clip((1.0-t)/.06,0,1),37.56,.14);put(sfx,kick(1.2),38.5,.4);sea(39.0,43.2,.05)
# room
ir=rs.randn(int(1.9*SR),2)*np.exp(-np.arange(int(1.9*SR))/SR*3.6)[:,None];ir=np.stack([bp(ir[:,c],240,5200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rev=lambda x,g:x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:n] for c in(0,1)],1)
music=rev(music,.33);sfx=rev(sfx,.2)
# ---- narration
VO=dict(sea=.75,seto=4.55,ferry=6.45,isl=8.7,names=12.25,shore=15.95,house=19.95,grow=22.75,rits=26.5,pine=28.35,tea=33.25,kag=39.0,tag=40.75)
vo=np.zeros(n);times={}
for k,t in VO.items():
    a,sr=sf.read(f'vo/vo_{k}.wav');a=resample_poly(a,2,1);a=bp(a,75,None);a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.17;i=int(t*SR);vo[i:i+len(a)]+=a[:n-i];times[k]=(t,round(t+len(a)/SR,2))
pk=np.abs(vo);vo=np.where(pk>.42,np.sign(vo)*(.42+.3*np.tanh((pk-.42)/.5)),vo);vo=vo+.18*bp(vo,3200,9000)
env=np.sqrt(np.maximum(0,sosfiltfilt(butter(2,3.0,'low',fs=SR,output='sos'),(np.abs(vo)>.006).astype(float))));env=np.clip(env,0,1)[:,None]
vs=np.stack([vo,vo],1);vs=vs+.07*np.stack([fftconvolve(vo,ir[:,c])[:n] for c in(0,1)],1)
bed=(music*(1-.58*env)+sfx*(1-.5*env))*.56
fade=np.clip((D-np.arange(n)/SR)/1.3,0,1)[:,None]**1.2
def master(x,tgt):
    import subprocess;x=x*fade;x=x/np.abs(x).max()*.8;sf.write('_m.wav',x,SR);return x
import json;json.dump(times,open('vo_times.json','w'))
sf.write('mix_full.wav',(vs+bed*.95)*fade*.9,SR);sf.write('mix_noVO.wav',(music+sfx)*fade*.9,SR)
rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);act=(env[:,0]>.6)
print('VO dB',round(rm(vs[act]),1),'bed under VO',round(rm(bed[act]),1),'bed open',round(rm(bed[~act]),1),'peak',np.abs(vs+bed*.95).max().round(2));print(times)
