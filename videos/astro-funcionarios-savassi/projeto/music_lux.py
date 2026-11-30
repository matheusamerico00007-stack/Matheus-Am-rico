# trilha "alto padrão": piano + cordas suaves + pulso discreto; cresce em BUILD, clímax em CLX, final em END
import sys, numpy as np, subprocess
SR=48000; out=sys.argv[1]; T,BUILD,CLX,END=map(float,sys.argv[2:6])
BPM=76; beat=60/BPM; bar=4*beat
N=int((T+2)*SR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(11)
def note(f): return 440*2**((f-69)/12)
def env_adsr(n,a,d,s,r,sus):
    e=np.zeros(n); A=int(a*SR); D=int(d*SR); Rr=int(r*SR); S=max(0,int(sus*SR)-A-D)
    seg=[np.linspace(0,1,A,endpoint=False),np.linspace(1,s,D,endpoint=False),np.full(S,s),np.linspace(s,0,Rr)]
    x=np.concatenate(seg)[:n]; e[:len(x)]=x; return e
def piano(t0,m,vel,dur=2.8,pan=0.0):
    f=note(m); n=int(dur*SR); t=np.arange(n)/SR
    w=sum(a*np.sin(2*np.pi*f*k*t*(1+0.0004*k*k)) for k,a in ((1,1),(2,.45),(3,.22),(4,.12),(5,.06),(6,.03)))
    e=np.exp(-t*(1.6+f/900))*(1-np.exp(-t*400))
    x=w*e*vel*0.16; i=int(t0*SR)
    if i>=N: return
    x=x[:N-i]; L[i:i+len(x)]+=x*(1-pan)*0.9; R[i:i+len(x)]+=x*(1+pan)*0.9
def pad(t0,ms,dur,vol):
    n=int(dur*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for m in ms:
        f=note(m)
        for det in (-0.12,0.0,0.11):
            ph=rng.random()*6.28; x+=np.sin(2*np.pi*f*(1+det/100)*t+ph)+0.35*np.sin(2*np.pi*2*f*(1+det/100)*t+ph)
    e=env_adsr(n,1.2,0.5,0.85,1.6,dur-1.6)
    x=x*e*vol/len(ms)/3; i=int(t0*SR)
    if i>=N: return
    x=x[:N-i]; L[i:i+len(x)]+=x; R[i:i+len(x)]+=np.roll(x,int(0.011*SR))
def sub(t0,m,dur,vol):
    n=int(dur*SR); t=np.arange(n)/SR; f=note(m)
    x=np.sin(2*np.pi*f*t)*np.exp(-t*1.2)*(1-np.exp(-t*60))*vol; i=int(t0*SR)
    if i>=N: return
    x=x[:N-i]; L[i:i+len(x)]+=x; R[i:i+len(x)]+=x
def tick(t0,vol):
    n=int(0.05*SR); x=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*90)*vol
    x=np.convolve(x,[1,-0.95],"same"); i=int(t0*SR)
    if i+n<N: L[i:i+n]+=x*0.8; R[i:i+n]+=x
# progressão: Dmaj9 – Bm9 – Gmaj7 – A6sus (elegante, aberta)
CH=[[50,57,62,64,66,69],[47,54,61,62,66],[43,50,57,59,62,66],[45,52,57,59,62,64]]
ARP=[[74,69,66,64],[73,69,66,62],[71,67,66,62],[69,64,62,59]]
t=0.0; k=0
while t<T:
    c=CH[k%4]; a=ARP[k%4]
    inten=0.55+0.45*min(1,max(0,(t-BUILD)/max(0.1,CLX-BUILD)))
    if t>=CLX: inten=1.0
    if t>=END: inten=0.4
    pad(t,[m+12 for m in c[1:4]]+[c[0]],bar+1.5,0.10*inten)
    sub(t,c[0]-12,bar,0.18*(0.6+0.4*inten))
    for j in range(8):
        tt=t+j*beat/2
        if tt>=T: break
        if j%2==0 or t>=BUILD: piano(tt,a[j%4]+(12 if (j>=4 and t>=BUILD) else 0),0.55+0.25*(j%2==0),pan=(-0.3 if j%2 else 0.3))
    if t>=BUILD and t<END:
        for j in range(8): tick(t+j*beat/2,0.035*inten*(1.3 if j%2==0 else 0.7))
    t+=bar; k+=1
# acorde final sustentado
piano(END,62,0.9,5.0); piano(END,66,0.7,5.0,0.2); piano(END,69,0.7,5.0,-0.2); piano(END,74,0.6,5.0); pad(END,[62,66,69,74],4.5,0.12); sub(END,38,4,0.25)
# reverb simples (multi-tap) e fade
def rev(x):
    y=x.copy()
    for d,g in ((0.031,.35),(0.047,.3),(0.071,.25),(0.113,.2),(0.167,.15),(0.241,.1)):
        s=int(d*SR); y[s:]+=x[:-s]*g
    return y
L=rev(L); R=rev(R)
st=np.stack([L,R],1)[:int(T*SR)]
f=int(1.0*SR); st[:f]*=np.linspace(0,1,f)[:,None]
st/=np.abs(st).max()+1e-9; st*=0.85
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s16le",out],input=st.astype(np.float32).tobytes(),check=True)
print("ok")
