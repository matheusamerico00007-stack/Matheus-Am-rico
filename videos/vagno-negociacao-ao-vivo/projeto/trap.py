# beat de "venda/negociação": trap 140 bpm (meio-tempo 70), 808, hats rápidos, stabs; DROP em DROP, final em END
import sys, numpy as np, subprocess
SR=48000; out=sys.argv[1]; T,DROP,END=map(float,sys.argv[2:5])
BPM=140; b=60/BPM; bar=4*b
N=int((T+2)*SR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(3)
def add(x,t,pan=0.0,g=1.0):
    i=int(t*SR)
    if i>=N or i<0: return
    x=x[:N-i]*g; L[i:i+len(x)]+=x*(1-pan); R[i:i+len(x)]+=x*(1+pan)
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR; f=50+120*np.exp(-t*40); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)*0.9
def b808(note,dur):
    n=int(dur*SR); t=np.arange(n)/SR; f=440*2**((note-69)/12)*(1+0.5*np.exp(-t*30)); ph=2*np.pi*np.cumsum(f)/SR
    x=np.tanh(2.2*np.sin(ph))*np.exp(-t*1.4); x[-int(0.02*SR):]*=np.linspace(1,0,int(0.02*SR)); return x*0.5
def snare():
    n=int(0.25*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n)
    nz=np.convolve(nz,[1,-0.6],"same"); return (nz*np.exp(-t*18)*0.35+np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.3)
def clap():
    n=int(0.2*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n); env=np.exp(-t*30)
    for d in (0.008,0.016): k=int(d*SR); env[k:]+=np.exp(-t[:n-k]*30)*0.6
    return np.convolve(nz,[1,-0.9],"same")*env*0.18
def hat(o=False):
    n=int((0.12 if o else 0.04)*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n); nz=np.diff(np.concatenate([[0],nz]))
    return nz*np.exp(-t*(25 if o else 90))*0.10
def stab(notes,dur=0.22):
    n=int(dur*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for m in notes:
        f=440*2**((m-69)/12)
        for d in (-0.15,0.15): x+=np.sign(np.sin(2*np.pi*f*(1+d/100)*t))*0.5+np.sin(2*np.pi*f*t)
    return x*np.exp(-t*7)*0.035
def riser(dur):
    n=int(dur*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n)
    sp=np.fft.rfft(nz); fq=np.fft.rfftfreq(n,1/SR); nz=np.fft.irfft(sp*(fq>800),n)
    return nz*(t/dur)**2*0.12
PROG=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(43,[55,59,62])]   # Am F C G
t=0.0; k=0
while t<T:
    root,ch=PROG[k%4]; hard=t>=DROP and t<END
    # 808 e kick
    for pos in ((0,0.0),(1,1.5),(2,2.5)) if hard else ((0,0.0),(2,2.0)):
        add(kick(),t+pos[1]*b,0,1.0 if hard else 0.6)
    add(b808(root-12,bar*0.9 if not hard else b*1.4),t,0,1.0 if hard else 0.55)
    if hard: add(b808(root-12,b*1.2),t+2.5*b,0,0.9)
    # caixa/palma no 3º tempo (meio-tempo)
    if hard or k%2==1: add(snare(),t+2*b,0,0.9); add(clap(),t+2*b,0.1,1.0)
    # hats: colcheias, com rolls de semicolcheias/fusas
    if hard:
        j=0.0
        while j<4:
            roll=(k%2==1 and j>=3)
            step=0.125 if roll else 0.5
            add(hat(),t+j*b,(-0.3 if int(j*2)%2 else 0.3),0.9 if int(j*2)%2==0 else 0.6); j+=step
        add(hat(True),t+3.5*b,0.2,0.8)
    # stabs
    for p in ((0.0,),(1.5,),(3.0,)) if hard else ((0.0,),):
        add(stab([m+12 for m in ch]),t+p[0]*b,(-0.2 if p[0]>0 else 0.2),1.0)
    t+=bar; k+=1
if DROP>1.2: add(riser(1.2),DROP-1.2,0,1.0)
# impacto final
add(kick(),END,0,1.2); add(b808(33,2.5),END,0,0.9); add(stab([57,60,64,69],1.5),END,0,1.6)
st=np.stack([L,R],1)[:int(T*SR)]
# leve compressão/saturação
st=np.tanh(st*1.4)/1.4
f=int(0.3*SR); st[:f]*=np.linspace(0,1,f)[:,None]
st/=np.abs(st).max()+1e-9; st*=0.9
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s16le",out],input=st.astype(np.float32).tobytes(),check=True)
print("ok")
