import subprocess,numpy as np,noisereduce as nr,sys,json
SR=48000; RAW=sys.argv[1]; OUT=sys.argv[2]
SEG={"9717":[(0.0,51.12)],"9728":[(0.0,18.25),(22.04,32.45)]}
def ld(n):
    b=subprocess.run(["ffmpeg","-v","error","-i",f"{RAW}/IMG_{n}.MOV","-ac","1","-ar",str(SR),"-af","highpass=f=90","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(b,np.float32).copy()
def lev(x,fr=480): return 20*np.log10(np.sqrt(np.convolve(x**2,np.ones(fr)/fr,"same")[::fr])+1e-7)
def bands(x,y):
    N=2048; fr=[(x[i:i+N],y[i:i+N]) for i in range(0,len(x)-N,N)]
    ex=np.array([np.sum(a**2) for a,b in fr]); top=ex>np.percentile(ex,80); low=ex<np.percentile(ex,15)
    fx=np.array([np.abs(np.fft.rfft(a*np.hanning(N)))**2 for a,b in fr]); fy=np.array([np.abs(np.fft.rfft(b*np.hanning(N)))**2 for a,b in fr]); fq=np.fft.rfftfreq(N,1/SR)
    o=[]
    for lo,hi in ((80,300),(300,1000),(1000,3000),(3000,8000)):
        m=(fq>=lo)&(fq<hi); o.append(f"{lo}-{hi} voz {10*np.log10(fy[top][:,m].sum()/fx[top][:,m].sum()):+.1f} ruído {10*np.log10(fy[low][:,m].sum()/fx[low][:,m].sum()):+.1f}")
    return " | ".join(o)
mode=sys.argv[3]
for n,segs in SEG.items():
    x=ld(n); parts=[x[int(a*SR):int(b*SR)] for a,b in segs]
    for k,p in enumerate(parts):
        f=int(0.015*SR); p[:f]*=np.linspace(0,1,f); p[-f:]*=np.linspace(1,0,f)
    x=np.concatenate(parts)
    e=lev(x); idx=np.where(e<=np.percentile(e,20))[0]; noise=np.concatenate([x[i*480:(i+1)*480] for i in idx])
    if mode=="A":
        y=nr.reduce_noise(y=x,sr=SR,y_noise=noise,stationary=True,prop_decrease=float(__import__("os").environ.get("PD","0.8")),n_fft=2048,freq_mask_smooth_hz=500,time_mask_smooth_ms=50)
    else:
        y=nr.reduce_noise(y=x,sr=SR,y_noise=noise,stationary=True,prop_decrease=float(__import__("os").environ.get("PD","0.8")),n_fft=2048,freq_mask_smooth_hz=500,time_mask_smooth_ms=50)
        y=nr.reduce_noise(y=y,sr=SR,stationary=False,prop_decrease=0.55,n_fft=2048,freq_mask_smooth_hz=400,time_mask_smooth_ms=60,time_constant_s=1.5)
    y=y.astype(np.float32)
    print(n,mode,"ruído",round(np.percentile(e,10),1),"->",round(np.percentile(lev(y),10),1),"|",bands(x,y))
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-c:a","pcm_s24le",f"{OUT}/v{n}_{mode}.wav"],input=y.tobytes(),check=True)
