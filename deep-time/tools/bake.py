"""Bakes cloud map (equirect, 8-bit), 3D noise volume and the asteroid mesh. Usage: bake.py OUT_DIR"""
import sys, numpy as np
from numba import njit, prange
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
out=sys.argv[1]
rng=np.random.default_rng(66); perm=rng.permutation(256).astype(np.int32); perm=np.concatenate([perm,perm])
G=rng.normal(size=(256,3)); G/=np.linalg.norm(G,axis=1)[:,None]; G=G.astype(np.float32)
@njit(fastmath=True,inline='always')
def f_(t): return t*t*t*(t*(t*6-15)+10)
@njit(fastmath=True)
def n3(x,y,z,perm,G,per=0):
    xi=int(np.floor(x)); yi=int(np.floor(y)); zi=int(np.floor(z)); fx=x-xi; fy=y-yi; fz=z-zi
    u=f_(fx); v=f_(fy); w=f_(fz); r=0.
    for i in range(2):
        for j in range(2):
            for k in range(2):
                a=xi+i; b=yi+j; c=zi+k
                if per: a%=per; b%=per; c%=per
                g=G[perm[perm[perm[a&255]+(b&255)]+(c&255)]]
                d=g[0]*(fx-i)+g[1]*(fy-j)+g[2]*(fz-k)
                r+=d*(u if i else 1-u)*(v if j else 1-v)*(w if k else 1-w)
    return r*1.5
@njit(fastmath=True)
def fbm(x,y,z,o,perm,G,lac=2.03,gain=.5):
    s=0.;a=1.;t=0.
    for i in range(o):
        s+=a*n3(x,y,z,perm,G); t+=a; a*=gain; x=x*lac+17.1; y=y*lac-9.3; z=z*lac+4.7
    return s/t
@njit(parallel=True,fastmath=True)
def clouds(W,H,perm,G,C):
    o=np.zeros((H,W),np.float32)
    for j in prange(H):
        la=np.pi*(.5-(j+.5)/H); cl=np.cos(la); y0=np.sin(la)
        for i in range(W):
            lo=2*np.pi*(i+.5)/W; x=cl*np.cos(lo); z=cl*np.sin(lo); y=y0
            # cyclones: rotate the sample point around storm centres
            for q in range(C.shape[0]):
                cx,cy,cz,R,S=C[q]; d=x*cx+y*cy+z*cz
                if d>np.cos(R*2.5):
                    ang=np.arccos(min(1.,d)); th=S*np.exp(-(ang/R)**2*1.6)*(1+.35*np.log(R/(ang+.012)) if ang<R else 1)
                    c=np.cos(th); s=np.sin(th)
                    px=cy*z-cz*y; py=cz*x-cx*z; pz=cx*y-cy*x
                    x,y,z=x*c+px*s+cx*d*(1-c), y*c+py*s+cy*d*(1-c), z*c+pz*s+cz*d*(1-c)
            wx=fbm(x*2.2+5,y*3.1,z*2.2,4,perm,G); wy=fbm(x*2.2-7,y*3.1+3,z*2.2,4,perm,G); wz=fbm(x*2.2+1,y*3.1-8,z*2.2+9,4,perm,G)
            a=x+.34*wx; b=y+.20*wy; c=z+.34*wz
            big=fbm(a*2.1,b*3.8,c*2.1,4,perm,G)
            w2=fbm(a*7,b*11,c*7,3,perm,G)
            det=fbm(a*10+.45*w2,b*15+.45*w2,c*10-.45*w2,9,perm,G,2.07,.64)
            strk=fbm(a*5,b*42,c*5,6,perm,G)
            band=.10*np.cos(la*6.2)+.05
            v=big*1.15+det*1.0+strk*.28*abs(np.sin(2*la))+band
            o[j,i]=v
    return o
C=[]
for lat,lon,R,S in [(18,-58,.10,3.6),(-32,-110,.16,-3.2),(44,-38,.22,3.4),(48,-150,.24,3.2),(-48,20,.24,-3.4),(14,138,.10,3.8),(-20,75,.12,-3.4),(38,165,.18,3.2),(52,30,.2,3),(-42,-170,.2,-3.2),(-50,-60,.2,-3)]:
    la,lo=np.radians(lat),np.radians(lon+180); C.append([np.cos(la)*np.cos(lo),np.sin(la),np.cos(la)*np.sin(lo),R*.8,S*.72])
W,H=8192,4096
c=clouds(W,H,perm,G,np.array(C))
lo,hi=np.percentile(c,[46,97.5]); c=np.clip((c-lo)/(hi-lo),0,1); c=c**1.15
Image.fromarray((c*255).astype(np.uint8)).save(f"{out}/clouds.jpg",quality=90)
# tiling 3D noise: r = low fbm (perlin-worley-ish billow), g = detail
@njit(parallel=True,fastmath=True)
def vol(N,perm,G):
    o=np.zeros((N,N,N,2),np.float32)
    for k in prange(N):
        for j in range(N):
            for i in range(N):
                for ch in range(2):
                    s=0.;a=1.;t=0.;p=4 if ch==0 else 8
                    for q in range(4):
                        f=p<<q; nv=n3(i/N*f+q*0,j/N*f,k/N*f,perm,G,f); s+=a*(1-2.2*abs(nv)); t+=a; a*=.52
                    o[k,j,i,ch]=s/t
    return o
v=vol(96,perm,G); 
for ch in range(2):
    a,b=np.percentile(v[...,ch],[1,99]); v[...,ch]=np.clip((v[...,ch]-a)/(b-a),0,1)
(v*255).astype(np.uint8).tofile(f"{out}/noise96.bin")
# asteroid: radius field on a lat/long grid, craters + ridged noise
@njit(parallel=True,fastmath=True)
def rock(U,V,perm,G,K):
    P=np.zeros((V+1,U+1,3),np.float32); 
    for j in prange(V+1):
        th=np.pi*j/V
        for i in range(U+1):
            ph=2*np.pi*(i%U)/U; x=np.sin(th)*np.cos(ph); y=np.cos(th); z=np.sin(th)*np.sin(ph)
            r=1+.34*fbm(x*.95+3,y*.95,z*.95,3,perm,G)
            rd=0.;a=1.;f=2.1
            for q in range(7):
                nv=1-abs(n3(x*f+q*3.1,y*f*1.5,z*f,perm,G))*2; rd+=a*nv*nv; a*=.48; f*=2.1
            r+=.085*(rd-1.0)
            for q in range(K.shape[0]):
                d=x*K[q,0]+y*K[q,1]+z*K[q,2]; R=K[q,3]
                if d>np.cos(R*1.9):
                    e=np.arccos(min(1.,d))/R
                    h=(e*e-1)*.62 if e<1 else 0.
                    h+=.26*np.exp(-((e-1.02)/.20)**2)
                    r+=h*R*.36
            r+=.010*fbm(x*30,y*30,z*30,5,perm,G,2.1,.6)
            P[j,i]=(x*r*1.30,y*r*.86,z*r*.80)
    return P
K=[]
for q in range(170):
    d=rng.normal(size=3); d/=np.linalg.norm(d); R=min(.42,.030*(rng.random()+1e-3)**-.62); K.append([*d,R])
U,V=1100,550
Pp=rock(U,V,perm,G,np.array(K)); du=np.roll(Pp[:,:-1],-1,1)-np.roll(Pp[:,:-1],1,1); du=np.concatenate([du,du[:,:1]],1); dv=np.gradient(Pp,axis=0)
N=np.cross(dv,du); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9
if (N*Pp).sum()<0: N=-N
N[0]=(0,1,0);N[-1]=(0,-1,0)
np.concatenate([Pp,N],2).astype(np.float32).tofile(f"{out}/rock.bin"); print("rock",Pp.shape,"extent",Pp.min((0,1)),Pp.max((0,1)))
