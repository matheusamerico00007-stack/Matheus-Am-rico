# NEGOCIAÇÃO AO VIVO – Vagno fechando negócio (estilo "G4": cortes rápidos, números na tela, técnicas, trap)
import sys, os, subprocess, json, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eng; eng.SPEED=1.0
from eng import *
import numpy as np
S=sys.argv[1]; D=f"{S}/ng"; SRC=f"{D}/IMG_2496.MOV"; B=f"{D}/build"; os.makedirs(B,exist_ok=True)
Y=(255,214,0); G=(34,214,110); WH=(255,255,255); BK=(0,0,0); RED=(255,70,70)
PIECES=[(168.72, 169.68), (194.66, 196.59), (0.0, 0.9), (2.84, 5.22), (6.5, 9.13), (30.18, 35.6), (39.12, 48.87), (55.14, 62.75), (85.3, 97.96), (105.72, 118.08), (121.54, 130.97), (135.12, 147.6), (168.72, 176.33), (186.92, 189.36), (190.32, 196.59), (224.3, 229.92)]
OUT=[];acc=0.0
for a,b in PIECES:
    a=round(a*FPS)/FPS; b=round(b*FPS)/FPS; OUT.append((a,b,acc)); acc+=b-a
END=acc; ENDC=3.4; T=END+ENDC
def o(t,k=None):
    """fonte -> saída (usa a 1ª peça que contém t, ou a peça k)"""
    rng_=[OUT[k]] if k is not None else OUT
    for a,b,s in rng_:
        if a-1e-6<=t<=b+1e-6: return s+t-a
    return None
def ok(t,k): return o(t,k)
print("END",round(END,2),"T",round(T,2),"(1.1x:",round(T/1.1,1),"s)")
tr=json.load(open(f"{D}/tr.json"))["2496"]; WRD=[w for s in tr for w in s["words"]]
FIX={"ITPI":"ITBI","minuto":"minuta","Mauro,":"","Mauro":""}
words=[]
for k,(a,b,s) in enumerate(OUT):
    for w in WRD:
        if a<=w[0]<b:
            tx=w[2].strip(); tx=FIX.get(tx,tx)
            if not tx: continue
            if tx in ("$",) : continue
            if tx.startswith(".") and words and words[-1][2][-1:].isdigit(): words[-1][2]+=tx; words[-1][1]=s+min(w[1],b)-a; continue
            if tx=="R": tx="R$"
            words.append([s+w[0]-a,s+min(w[1],b)-a,tx])
# ---------- elementos ----------
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pop(t,t0,d=0.28): u=(t-t0)/d; return (1.35-0.35*ease_out_back(min(1,max(0,u)))), min(1,max(0,u*3))
def txt_sh(cv,xy,s,f,col,a,anchor="mm",stroke=6):
    if a<=0: return
    ImageDraw.Draw(cv).text(xy,s,font=f,fill=col+(int(255*a),),anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0,int(255*a)))
def pill(cv,t,t0,t1,s,y,bg=Y,fg=BK,size=44,label=None):
    if not (t0<=t<t1): return
    sc,a=pop(t,t0); a*=1-ease((t-(t1-0.2))/0.2)
    f=font("black",int(size*sc)); d=ImageDraw.Draw(cv); bb=d.textbbox((W/2,y),s,font=f,anchor="mm")
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rounded_rectangle((bb[0]-30,bb[1]-20,bb[2]+30,bb[3]+20),18,fill=bg+(int(245*a),)); dp.text((W/2,y),s,font=f,fill=fg+(int(255*a),),anchor="mm")
    if label:
        fl=font("black",int(26*sc)); dp.rounded_rectangle((W/2-150,bb[1]-62,W/2+150,bb[1]-24),12,fill=(0,0,0,int(220*a))); dp.text((W/2,bb[1]-43),label,font=fl,fill=bg+(int(255*a),),anchor="mm")
    cv.alpha_composite(p)
def money(cv,t,t0,t1,label,value,y=1220,col=G,v0=None,v1=None,fmt=None):
    if not (t0<=t<t1): return
    sc,a=pop(t,t0,0.3); a*=1-ease((t-(t1-0.2))/0.2)
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rounded_rectangle((110,y-120,970,y+95),30,fill=(10,10,12,int(225*a)),outline=col+(int(255*a),),width=5)
    dp.text((540,y-72),label,font=font("black",34),fill=col+(int(255*a),),anchor="mm")
    if v0 is not None:
        u=ease((t-t0)/0.7); v=int(v0+(v1-v0)*u); value=fmt(v)
    dp.text((540,y+18),value,font=font("black",int(96*min(1.12,sc))),fill=WH+(int(255*a),),anchor="mm")
    cv.alpha_composite(p)
brl=lambda v: "R$ "+f"{v:,}".replace(",",".")
els=[]
# GANCHO: "Fechado?" "Fechado." + "Unidade 1703 é sua"
def gancho(cv,t):
    if t<OUT[1][2]:
        pill(cv,t,0.05,OUT[1][2],"FECHADO AO VIVO",300,RED,WH,52)
    else:
        sc,a=pop(t,OUT[1][2]+0.35,0.3)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
        d.rounded_rectangle((140,820,940,1060),26,outline=G+(int(255*a),),width=10)
        f=font("black",int(110*sc)); d.text((540,900),"NEGÓCIO",font=f,fill=G+(int(255*a),),anchor="mm"); d.text((540,1000),"FECHADO",font=f,fill=G+(int(255*a),),anchor="mm")
        lay=lay.rotate(-6,center=(540,940),resample=Image.BICUBIC); cv.alpha_composite(lay)
els.append(Func(gancho,0.0,OUT[2][2]))
# título
def titulo(cv,t):
    t0=OUT[2][2]; t1=OUT[5][2]
    a=ease((t-t0)/0.25)*(1-ease((t-(t1-0.25))/0.25))
    if a<=0: return
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.rectangle((0,150,W,560),fill=(0,0,0,int(170*a)))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))
    d=ImageDraw.Draw(cv)
    for k,(s,col,sz) in enumerate((("COMO O VAGNO FECHOU",WH,64),("UM APÊ DE R$ 762 MIL",Y,80),("NUMA LIGAÇÃO",WH,64))):
        sc,aa=pop(t,t0+k*0.25,0.3); aa*=a
        txt_sh(cv,(540,250+k*105),s,font("black",int(sz*sc)),col,aa,stroke=5)
els.append(Func(titulo,OUT[2][2],OUT[5][2]))
# técnicas (rótulo de aula)
els.append(Func(lambda cv,t: pill(cv,t,ok(7.82,4),OUT[5][2],"JÁ ABRE FALANDO EM FECHAR",1000,Y,BK,40,"TÉCNICA 1"),ok(7.82,4),OUT[5][2]))
els.append(Func(lambda cv,t: pill(cv,t,ok(85.86,8),ok(97.8,8),"MOSTRA A ESTRATÉGIA PRONTA",1000,Y,BK,40,"TÉCNICA 2"),ok(85.86,8),ok(97.8,8)))
els.append(Func(lambda cv,t: pill(cv,t,ok(170.18,12),ok(174.5,12),"FECHAMENTO PRESUMIDO",1000,Y,BK,44,"TÉCNICA 3"),ok(170.18,12),ok(174.5,12)))
# números
els.append(Func(lambda cv,t: money(cv,t,ok(32.88,5),OUT[6][2],"UNIDADE COM DESCONTO","",v0=700000,v1=762828,fmt=brl),ok(32.88,5),OUT[6][2]))
els.append(Func(lambda cv,t: money(cv,t,ok(40.74,6),ok(44.9,6),"AVALIAÇÃO DA CAIXA","R$ 710.000",col=Y),ok(40.74,6),ok(44.9,6)))
els.append(Func(lambda cv,t: money(cv,t,ok(44.92,6),OUT[7][2],"FINANCIA 90% = JÁ APROVADO","",v0=0,v1=639000,fmt=brl),ok(44.92,6),OUT[7][2]))
els.append(Func(lambda cv,t: money(cv,t,ok(59.7,7),OUT[8][2],"DIFERENÇA","R$ 123.800",col=Y),ok(59.7,7),OUT[8][2]))
els.append(Func(lambda cv,t: money(cv,t,ok(92.86,8),ok(95.3,8),"ENTRADA PRA CONSTRUTORA","R$ 123.800",col=Y),ok(92.86,8),ok(95.3,8)))
els.append(Func(lambda cv,t: money(cv,t,ok(95.34,8),OUT[9][2],"FINANCIAMENTO","R$ 639.000"),ok(95.34,8),OUT[9][2]))
def cenarios(cv,t):
    t0=OUT[9][2]; t1=OUT[11][2]; a=ease((t-t0)/0.3)*(1-ease((t-(t1-0.25))/0.25))
    if a<=0: return
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rounded_rectangle((60,930,1020,1420),30,fill=(10,10,12,int(225*a)))
    dp.text((540,985),"OS 2 CENÁRIOS DO CLIENTE",font=font("black",40),fill=Y+(int(255*a),),anchor="mm")
    for k,(tit,sub,val,ts) in enumerate((("CAIXA LIBERA O FGTS","financia só",539000,115.66),("CAIXA NÃO LIBERA","já aprovado",639000,127.16))):
        kk=9 if k==0 else 10; tt=ok(ts,kk) if k==0 else ok(ts,kk)
        x=300+k*480; aa=ease((t-(ok(108.46,9) if k==0 else ok(121.94,10)))/0.3)*a
        if aa<=0: continue
        dp.rounded_rectangle((x-215,1040,x+215,1390),24,outline=G+(int(255*aa),),width=4)
        dp.text((x,1095),tit,font=font("black",30),fill=WH+(int(255*aa),),anchor="mm")
        dp.text((x,1160),sub,font=font("bold",32),fill=(200,200,200,int(255*aa)),anchor="mm")
        if t>=tt:
            u=ease((t-tt)/0.6); v=int(val*u); dp.text((x,1250),brl(v),font=font("black",58),fill=G+(int(255*aa),),anchor="mm")
            dp.text((x,1335),"✓",font=font("black",50),fill=G+(int(255*aa*u),),anchor="mm")
    cv.alpha_composite(p)
els.append(Func(cenarios,OUT[9][2],OUT[11][2]))
els.append(Func(lambda cv,t: money(cv,t,ok(144.94,11),OUT[12][2],"ENTRADA TOTAL (APÊ + VAGA)","",v0=0,v1=148578,fmt=brl),ok(144.94,11),OUT[12][2]))
# FECHADO + unidade 1703
def fechado(cv,t,t0,t1,l1="FECHADO",l2=None):
    if not (t0<=t<t1): return
    sc,a=pop(t,t0,0.3); a*=1-ease((t-(t1-0.2))/0.2)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.rounded_rectangle((150,960,930,1180 if not l2 else 1260),26,outline=G+(int(255*a),),width=10,fill=(0,0,0,int(120*a)))
    d.text((540,1060),l1,font=font("black",int((118 if len(l1)<9 else 92)*sc)),fill=G+(int(255*a),),anchor="mm")
    if l2: d.text((540,1180),l2,font=font("black",int(70*sc)),fill=WH+(int(255*a),),anchor="mm")
    lay=lay.rotate(-5,center=(540,1090),resample=Image.BICUBIC); cv.alpha_composite(lay)
els.append(Func(lambda cv,t: fechado(cv,t,ok(169.48,12),ok(170.1,12)),ok(169.48,12),ok(170.1,12)))
els.append(Func(lambda cv,t: fechado(cv,t,ok(195.0,14),OUT[15][2],"UNIDADE 1703","É SUA ✓"),ok(195.0,14),OUT[15][2]))
random.seed(9); CONF=[(random.uniform(0,W),random.uniform(-400,0),random.uniform(-80,80),random.uniform(500,900),random.choice([Y,G,WH]),random.uniform(8,16)) for _ in range(120)]
def confete(cv,t,t0,dur=2.0):
    u=t-t0
    if u<0 or u>dur: return
    d=ImageDraw.Draw(cv); a=1-ease((u-(dur-0.4))/0.4)
    for (x,y,vx,vy,c,s) in CONF:
        xx=x+vx*u; yy=y+vy*u+300*u*u
        if 0<yy<H: d.rectangle((xx,yy,xx+s,yy+s*0.6),fill=c+(int(230*a),))
for t0 in (OUT[1][2]+0.35,ok(195.0,14)):
    els.append(Func(lambda cv,t,t0=t0: confete(cv,t,t0),t0,t0+2.0))
# final: aula + CTA
els.append(Func(lambda cv,t: pill(cv,t,ok(228.30,15),END,"MAIS UM ✓",1000,G,BK,64),ok(228.30,15),END))
def cta(cv,t):
    u=t-END; lay=Image.new("RGBA",(W,H),(8,8,10,255)); d=ImageDraw.Draw(lay)
    for k,(s,col,sz,dl) in enumerate((("CORRETOR,",WH,84,0.0),("QUER FECHAR",WH,84,0.15),("NEGÓCIO ASSIM?",Y,90,0.3))):
        sc,a=pop(t,END+dl,0.3); d.text((540,700+k*112),s,font=font("black",int(sz*sc)),fill=col+(int(255*a),),anchor="mm")
    sc,a=pop(t,END+0.9,0.3)
    d.rounded_rectangle((170,1080,910,1200),60,fill=G+(int(255*a),)); d.text((540,1140),"VEM PRO TIME DO VAGNO",font=font("black",int(44*sc)),fill=BK+(int(255*a),),anchor="mm")
    a2=ease((u-1.4)/0.4); d.text((540,1270),"MyBroker · chama no direct",font=font("bold",40),fill=(220,220,220,int(255*a2)),anchor="mm")
    cv.alpha_composite(lay)
els.append(Func(cta,END,T))
if os.environ.get("PREVIEW"):
    for t in [float(x) for x in os.environ["PREVIEW"].split(",")]:
        cv=Image.new("RGBA",(W,H),(90,90,100,255))
        for e in els:
            if getattr(e,"t0",0)<=t<getattr(e,"t1",T): e.draw(cv,t)
        cv.convert("RGB").resize((270,480)).save(f"{B}/pv_{t:06.2f}.png")
    sys.exit()
ov=f"{B}/overlay.mov"
if not os.path.exists(ov): render_overlay(els,T,ov)
# legendas (palavra a palavra, caixa alta, destaque amarelo)
st=["Style: Cap,Inter Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,2,70,70,300,1"]
ev=word_captions(words,"Cap","&H00D6FF&",END,maxw=3,maxc=16,upper=True)
assf=f"{B}/c.ass"; open(assf,"w").write(ass_head(st)+"\n".join(ev)+"\n")
# base: HDR->SDR correto, zoom alternado + "soco" de zoom no início de cada corte
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
GR="eq=contrast=1.08:saturation=1.12:gamma=0.98,unsharp=5:5:0.5"
base=f"{B}/base.mkv"
if not os.path.exists(base):
    ins=[];fg=[];labs=[]
    for k,(a,b,s) in enumerate(OUT):
        n=round((b-a)*FPS); ins+=["-ss",f"{a:.3f}","-t",f"{b-a+0.5:.3f}","-i",SRC]
        z0=1.0 if k%2==0 else 1.14
        zexpr=f"{z0}+0.08*max(0,1-t/0.25)"
        fg.append(f"[{k}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{TM},scale=w='trunc(1080*({zexpr})/2)*2':h='trunc(1920*({zexpr})/2)*2':eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.25,{GR},setsar=1,format=yuv420p[v{k}]")
        labs.append(f"[v{k}]")
    nfe=round(ENDC*FPS); fg.append(f"color=c=0x08080a:s=1080x1920:r={FPS},trim=end_frame={nfe},setpts=PTS-STARTPTS,format=yuv420p[ve]"); labs.append("[ve]")
    fg.append("".join(labs)+f"concat=n={len(labs)}:v=1:a=0[v]")
    run(ins+["-filter_complex",";".join(fg),"-map","[v]","-c:v","libx264","-crf","16","-preset","fast",base])
# voz: peças concatenadas (com micro-fades) e limpeza de ruído
voz_raw=f"{B}/voz_raw.wav"
if not os.path.exists(voz_raw):
    p=[];l=[]
    for k,(a,b,s) in enumerate(OUT):
        p.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.4f}:d=0.015[a{k}]"); l.append(f"[a{k}]")
    run(["-i",SRC,"-filter_complex",";".join(p)+";"+"".join(l)+f"concat=n={len(l)}:v=0:a=1[o]","-map","[o]","-ac","1","-ar","48000",voz_raw])
voz=f"{B}/voz_clean.wav"
if not os.path.exists(voz):
    import noisereduce as nr
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",voz_raw,"-f","f32le","-ac","1","-ar","48000","-"],capture_output=True).stdout,np.float32).copy()
    e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(480)/480,"same")[::480])+1e-7); idx=np.where(e<=np.percentile(e,15))[0]
    noise=np.concatenate([x[i*480:(i+1)*480] for i in idx])
    y=nr.reduce_noise(y=x,sr=48000,y_noise=noise,stationary=True,prop_decrease=0.75,n_fft=2048,freq_mask_smooth_hz=500,time_mask_smooth_ms=50).astype(np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s24le",voz],input=y.tobytes(),check=True)
# efeitos: whoosh nos cortes, "ka-ching" nos fechamentos, "hit" nos números
def sfx_track():
    SR=48000; n=int((T+1)*SR); x=np.zeros(n); rng=np.random.default_rng(1)
    def put(sig,t,g):
        i=int(t*SR); sig=sig[:n-i]; x[i:i+len(sig)]+=sig*g
    def whoosh():
        L=int(0.35*SR); w=rng.standard_normal(L); sp=np.fft.rfft(w); f=np.fft.rfftfreq(L,1/SR); w=np.fft.irfft(sp*np.exp(-((f-1800)/1400)**2),L)
        return w*np.sin(np.linspace(0,np.pi,L))**2/np.abs(w).max()
    def hit():
        L=int(0.25*SR); t=np.arange(L)/SR; return np.sin(2*np.pi*(60+80*np.exp(-t*30))*t)*np.exp(-t*12)
    def kaching():
        L=int(0.9*SR); t=np.arange(L)/SR; s=np.zeros(L)
        for f0,dl in ((2637,0.0),(3520,0.07),(4186,0.12)):
            k=int(dl*SR); tt=t[:L-k]; s[k:]+=np.sin(2*np.pi*f0*tt)*np.exp(-tt*6)*0.5
        s[:int(0.05*SR)]+=rng.standard_normal(int(0.05*SR))*np.exp(-t[:int(0.05*SR)]*80)*0.6
        return s
    for k in range(1,len(OUT)): put(whoosh(),OUT[k][2]-0.12,0.18)
    for tt in (ok(32.88,5),ok(40.74,6),ok(44.92,6),ok(59.7,7),ok(92.86,8),ok(95.34,8),ok(115.66,9),ok(127.16,10),ok(144.94,11),ok(7.82,4),ok(85.86,8),ok(170.18,12)): put(hit(),tt,0.35)
    for tt in (OUT[1][2]+0.35,ok(169.48,12),ok(195.0,14),ok(228.30,15)): put(kaching(),tt,0.30)
    put(hit(),END,0.5)
    out=f"{B}/sfx.wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s16le",out],input=x.astype(np.float32).tobytes(),check=True); return out
sfx=sfx_track()
mus=f"{B}/music.wav"
subprocess.run(["python3","-I",f"{D}/trap.py",mus,f"{T:.3f}",f"{OUT[2][2]:.3f}",f"{END:.3f}"],check=True)
VC=("highpass=f=90,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=3,equalizer=f=6000:t=q:w=1.0:g=1.5,deesser=i=0.2,"
    "acompressor=threshold=-24dB:ratio=4:attack=8:release=180:makeup=4,dynaudnorm=f=200:g=11:m=12,loudnorm=I=-14:TP=-2:LRA=6,aresample=48000,aformat=channel_layouts=mono")
fgc=[f"[0:v]format=yuv420p[bv]",f"[1:v]format=yuva420p[ov]",
     f"[bv][ov]overlay=0:0:eof_action=pass,ass={assf}:fontsdir=/usr/share/fonts,format=yuv420p[vo]",
     f"[2:a]{VC},apad=whole_dur={T:.3f},aformat=channel_layouts=stereo,asplit[vz][key]",
     f"[3:a]volume=0.26,aformat=channel_layouts=stereo[mu]",
     "[mu][key]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[md]",
     f"[4:a]aformat=channel_layouts=stereo[fx]",
     f"[vz][md][fx]amix=inputs=3:duration=first:normalize=0,atrim=0:{T:.3f},loudnorm=I=-13:TP=-1.2:LRA=8,alimiter=limit=0.9[ao]"]
run(["-i",base,"-i",ov,"-i",voz,"-i",mus,"-i",sfx,"-filter_complex",";".join(fgc),"-map","[vo]","-map","[ao]","-t",f"{T:.3f}",
     "-c:v","libx264","-preset","medium","-crf","18","-maxrate","10M","-bufsize","20M","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{B}/final.mp4"])
print("ok",round(END,2),round(T,2))
