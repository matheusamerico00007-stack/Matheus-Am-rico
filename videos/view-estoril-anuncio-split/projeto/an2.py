# ANÚNCIO VIEW ESTORIL v2 – no estilo da referência: split 50/50 (imagem em cima, você embaixo), títulos minimalistas, cartão branco, 1.1x
import sys, os, subprocess, json, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eng; eng.SPEED=1.0
from eng import *
import numpy as np
S=sys.argv[1]; D=f"{S}/an"; B=f"{D}/build2"; os.makedirs(B,exist_ok=True); FT=f"{S}/fonts/ttf"
def MS(w,s): return ImageFont.truetype(f"{FT}/montserrat-{w}.ttf",s)
def BB(s): return ImageFont.truetype(f"{FT}/bebas-neue-400.ttf",s)
def UBf(w,s): return ImageFont.truetype(f"{FT}/unbounded-{w}.ttf",s)
WH=(255,255,255); INK=(14,18,26); ACC=(92,184,255); GREY=(190,196,206)
A_END=31.80; B_DUR=4.40; END=A_END+B_DUR; ENDC=2.0; T=END+ENDC; HALF=960
# blocos: (início, fim, modo, fonte, t0_fonte, kicker, título, sub)
BL=[(0.00,1.25,"face",None,0,"RECADO","QUER MORAR NO BURITIS?",None),
    (1.25,2.50,"split","ref",0.2,"BURITIS · ESTORIL",None,None),
    (2.50,4.60,"split","ref",10.0,"NOVO LANÇAMENTO",None,None),
    (4.60,6.75,"full","ref",41.0,"NOVO LANÇAMENTO EMCCAMP","VIEW ESTORIL","3 TORRES RESIDENCIAIS"),
    (6.75,8.35,"split","ref",27.2,"2 E 3 QUARTOS",None,None),
    (8.35,11.85,"card",None,0,None,None,None),
    (11.85,14.72,"split","ref",30.0,"LAZER COMPLETO",None,None),
    (14.72,16.10,"split","ref",37.0,"QUADRA DE AREIA",None,None),
    (16.10,16.86,"split","ref",33.0,"PISCINA",None,None),
    (16.86,18.38,"split","ref",39.0,"SALÃO DE FESTAS E JOGOS",None,None),
    (18.38,19.60,"split","img",0,"BRINQUEDOTECA",None,None),
    (19.60,24.40,"split","ref",45.0,"OPEN MALL NA FRENTE DO PRÉDIO",None,None),
    (24.40,26.95,"split","ref",52.0,"PERTO DE TUDO",None,None),
    (26.95,31.80,"split","ref",69.0,"ÚLTIMA OPORTUNIDADE",None,None),
    (A_END,END,"face2",None,0,"PLANTAS E CONDIÇÕES","AGENDE SUA VISITA","ME CHAMA AQUI"),
    (END,T,"end",None,0,None,None,None)]
def mode_at(t):
    for a,b,m,*_ in BL:
        if a<=t<b: return m
    return "end"
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def spaced(d,xy,txt,f,col,track=0.32):
    ws=[d.textlength(c,font=f) for c in txt]; tw=sum(ws)+track*f.size*(len(txt)-1); x=xy[0]-tw/2
    for c,w in zip(txt,ws): d.text((x,xy[1]),c,font=f,fill=col,anchor="lm"); x+=w+track*f.size
def shadowed(cv,fn,blur=8,alpha=150):
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); fn(ImageDraw.Draw(sh),(0,0,0,alpha)); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
els=[]
def titleblock(cv,t,t0,t1,kick,title,sub,y0=230):
    a=ease((t-t0)/0.3)*(1-ease((t-(t1-0.2))/0.2))
    if a<=0: return
    dx=int((1-ease((t-t0)/0.35))*-40); X=80+dx
    def draw(d,sh=False):
        c=lambda col,al=255: ((0,0,0,int(160*a)) if sh else col+(int(al*a),))
        hbar=0
        if kick: spaced_l(d,(X+28,y0),kick,UBf(500,24),c(ACC),0.18); hbar+=40
        if title: d.text((X+24,y0+30),title,font=BB(124),fill=c(WH),anchor="lt"); hbar+=128
        if sub: spaced_l(d,(X+28,y0+30+132),sub,UBf(500,22),c(WH,230),0.18); hbar+=40
        if not sh: d.rectangle((X,y0-14,X+9,y0+hbar+6),fill=ACC+(int(255*a),))
    shadowed(cv,lambda d,cc: draw(d,True),blur=10)
    draw(ImageDraw.Draw(cv))
def spaced_l(d,xy,txt,f,col,track=0.2):
    x=xy[0]
    for ch in txt:
        d.text((x,xy[1]),ch,font=f,fill=col,anchor="lm"); x+=d.textlength(ch,font=f)+track*f.size
def kicker_only(cv,t,t0,t1,kick):
    a=ease((t-t0)/0.25)*(1-ease((t-(t1-0.15))/0.15))
    if a<=0: return
    dx=int((1-ease((t-t0)/0.3))*-40); X=70+dx
    f=BB(86); d0=ImageDraw.Draw(cv); tw=d0.textlength(kick,font=f)
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rectangle((X,96,X+tw+44,196),fill=(8,12,20,int(200*a)))
    dp.rectangle((X,96,X+10,196),fill=ACC+(int(255*a),))
    dp.text((X+28,148),kick,font=f,fill=WH+(int(255*a),),anchor="lm")
    cv.alpha_composite(p)
for a,b,m,src,s0,k,ti,su in BL:
    if m in ("face","full","face2") and (k or ti): els.append(Func(lambda cv,t,a=a,b=b,k=k,ti=ti,su=su: titleblock(cv,t,a,b if b<END else T,k,ti,su),a,(b if b<END else END)))
    elif m=="split" and k: els.append(Func(lambda cv,t,a=a,b=b,k=k: kicker_only(cv,t,a,b,k),a,b))
HANDLE="@MATHEUSAMERICO.CORRETOR"
def ig_icon(d,x,y,s,col):
    d.rounded_rectangle((x,y,x+s,y+s),int(s*0.28),outline=col,width=max(2,s//11))
    r=s*0.24; d.ellipse((x+s/2-r,y+s/2-r,x+s/2+r,y+s/2+r),outline=col,width=max(2,s//11))
    d.ellipse((x+s*0.72,y+s*0.17,x+s*0.83,y+s*0.28),fill=col)
def handle(cv,t):
    m=mode_at(t)
    if m in ("card","end","full"): return
    a=1.0
    for a0,b0,mm,*_ in BL:
        if a0<=t<b0: a=ease((t-a0)/0.25) if mm!=mode_at(a0-0.01) else 1.0
    y=HALF+60 if m=="split" else 560
    p=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(p)
    ig_icon(d,W-215,y,52,(255,255,255,int(240*a)))
    f=UBf(600,17); tw=d.textlength(HANDLE,font=f); d.text((W-189,y+76),HANDLE,font=f,fill=(255,255,255,int(240*a)),anchor="mm")
    sh=p.filter(ImageFilter.GaussianBlur(4)); sh.putalpha(sh.getchannel("A").point(lambda v:int(v*0.6)))
    blk=Image.new("RGBA",(W,H),(0,0,0,0)); blk.putalpha(sh.getchannel("A")); cv.alpha_composite(blk); cv.alpha_composite(p)
els.append(Func(handle,0,END))
# cartão branco de preço (como a referência)
def card(cv,t):
    t0,t1=8.35,11.85; u=t-t0
    lay=Image.new("RGBA",(W,H),(250,250,248,255)); d=ImageDraw.Draw(lay)
    spaced(d,(540,690),"UNIDADES",UBf(700,30),INK+(int(255*ease(u/0.3)),),0.3)
    spaced(d,(540,755),"A PARTIR DE",UBf(500,22),(40,110,190,int(255*ease((u-0.2)/0.3))),0.35)
    v=int(320+100*ease((u-0.45)/0.9)); a=ease((u-0.4)/0.3)
    col=tuple(int(c*(0.35+0.65*ease((u-1.2)/0.3))+235*(1-(0.35+0.65*ease((u-1.2)/0.3)))) for c in INK)
    d.text((540,885),f"R$ {v} MIL",font=BB(210),fill=col+(int(255*a),),anchor="mm")
    a2=ease((u-1.5)/0.4)
    d.text((540,1010),"2 E 3 QUARTOS",font=UBf(600,36),fill=INK+(int(255*a2),),anchor="mm")
    d.text((540,1065),"condições facilitadas*",font=MS(600,34),fill=(110,118,130,int(255*a2)),anchor="mm")
    d.line((490,1120,590,1120),fill=(40,110,190)+(int(255*a2),),width=3)
    spaced(d,(540,1165),"VIEW ESTORIL",UBf(500,22),(130,136,146,int(255*a2)),0.4)
    d.text((540,1860),"*Condições sujeitas a análise de crédito.",font=MS(500,22),fill=(150,154,160,int(255*a2)),anchor="mm")
    a0=ease(u/0.2)*(1-ease((t-(t1-0.15))/0.15)); lay.putalpha(lay.getchannel("A").point(lambda x:int(x*a0)))
    cv.alpha_composite(lay)
els.append(Func(card,8.35,11.85))
# final escurecendo
def endf(cv,t):
    u=t-END; lay=Image.new("RGBA",(W,H),(8,9,12,int(235*ease(u/0.5)))); d=ImageDraw.Draw(lay)
    a=ease((u-0.3)/0.4)
    spaced(d,(540,800),"PLANTAS E CONDIÇÕES",UBf(500,24),ACC+(int(255*a),),0.25)
    d.text((540,895),"AGENDE SUA VISITA",font=BB(130),fill=WH+(int(255*a),),anchor="mm")
    d.line((500,975,580,975),fill=WH+(int(200*a),),width=2)
    spaced(d,(540,1015),"VIEW ESTORIL · ME CHAMA NO DIRECT",UBf(500,22),WH+(int(230*a),),0.2)
    a2=ease((u-0.7)/0.4)
    if a2>0:
        g=Image.new("RGBA",(150,150)); gp=np.zeros((150,150,4),np.uint8); yy,xx=np.mgrid[0:150,0:150]; tt=np.clip((xx+150-yy)/300,0,1)[...,None]
        c1=np.array([254,218,117]); c2=np.array([214,41,118]); c3=np.array([79,91,213])
        col=np.where(tt<0.5,c1+(c2-c1)*(tt/0.5),c2+(c3-c2)*((tt-0.5)/0.5)); gp[...,:3]=col.astype(np.uint8); gp[...,3]=0
        m=Image.new("L",(150,150),0); ImageDraw.Draw(m).rounded_rectangle((0,0,149,149),40,fill=int(255*a2))
        g=Image.fromarray(gp,"RGBA"); g.putalpha(m); ig_icon(ImageDraw.Draw(g),27,27,96,(255,255,255,int(255*a2)))
        lay.alpha_composite(g,(465,1110))
        d.text((540,1310),HANDLE,font=UBf(600,30),fill=WH+(int(255*a2),),anchor="mm")
    d.text((540,1860),"Imagens ilustrativas. Condições sujeitas a análise de crédito.",font=MS(500,20),fill=(150,154,160,int(255*a)),anchor="mm")
    cv.alpha_composite(lay)
els.append(Func(endf,END,T))
if os.environ.get("PREVIEW"):
    for t in [float(x) for x in os.environ["PREVIEW"].split(",")]:
        cv=Image.new("RGBA",(W,H),(90,100,110,255))
        if mode_at(t)=="split": ImageDraw.Draw(cv).rectangle((0,HALF,W,H),fill=(60,70,80,255))
        for e in els:
            if getattr(e,"t0",0)<=t<getattr(e,"t1",T): e.draw(cv,t)
        cv.convert("RGB").resize((270,480)).save(f"{B}/pv_{t:06.2f}.png")
    sys.exit()
ov=f"{B}/overlay.mov"
if not os.path.exists(ov): render_overlay(els,T,ov)
# legendas: pequenas, caixa alta; no split ficam na linha do meio
tr=json.load(open(f"{D}/tr.json"))
FIX={"Encampo,":"Emccamp,","Serum":"seu","agente":"agende","Apartamento.":"apartamento."}
def wl(n,off,lim):
    o=[]
    for s in tr[n]:
        for w in s["words"]:
            if w[0]<lim: o.append([w[0]+off,min(w[1],lim)+off,FIX.get(w[2].strip(),w[2].strip())])
    return o
WS=wl("9783",0,A_END)+wl("9765",A_END,B_DUR)
chunks=[];cur=[]
for w in WS:
    cur.append(w)
    if len(cur)>=3 or w[2][-1:] in ".,?!" or sum(len(x[2]) for x in cur)>16: chunks.append(cur); cur=[]
if cur: chunks.append(cur)
ev=[]
for i,ch in enumerate(chunks):
    st=ch[0][0]; en=min(chunks[i+1][0][0] if i+1<len(chunks) else END, ch[-1][1]+0.4)
    m=mode_at(st+0.02)
    if m in ("card","end"): continue
    y={"split":HALF,"face":1420,"face2":1420,"full":1500}[m]
    txt=" ".join(x[2].rstrip(",.?!") for x in ch).upper()
    ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\an5\\pos(540,{y})\\fad(60,60)}}{txt}")
sty=["Style: Cap,Bebas Neue,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1.5,0,1,4.5,2,5,60,60,0,1"]
assf=f"{B}/c.ass"; open(assf,"w").write(ass_head(sty)+"\n".join(ev)+"\n")
# ---------- base ----------
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
GR="eq=contrast=1.04:saturation=1.06,unsharp=5:5:0.4"
base=f"{B}/base.mkv"
if not os.path.exists(base):
    ins=[];fg=[];labs=[]
    def inp(args): ins.extend(args); return len([x for x in ins if x=="-i"])-1
    for k,(a,b,m,src,s0,*_r) in enumerate(BL):
        n=round(b*FPS)-round(a*FPS)
        if m in ("face","split"):
            i=inp(["-ss",f"{a:.3f}","-t",f"{b-a+0.4:.3f}","-i",f"{D}/IMG_9783.MOV"])
            fg.append(f"[{i}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{TM},scale=1080:1920:flags=lanczos,{GR},setsar=1,format=yuv420p[f{k}]")
        if m=="face": fg.append(f"[f{k}]null[v{k}]")
        if m=="split":
            fg.append(f"[f{k}]crop=1080:{HALF}:0:470[fb{k}]")
            if src=="ref":
                j=inp(["-ss",f"{s0:.3f}","-t",f"{b-a+0.4:.3f}","-i",f"{D}/ref.mp4"])
                fg.append(f"[{j}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale=-2:{HALF}:flags=lanczos,crop=1080:{HALF},unsharp=5:5:0.6,eq=saturation=1.05,setsar=1,format=yuv420p[t{k}]")
            else:
                j=inp(["-loop","1","-t",f"{b-a+0.4:.3f}","-i",f"{D}/brinq.png"])
                fg.append(f"[{j}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,split[ia{k}][ib{k}];[ia{k}]scale=1080:{HALF}:force_original_aspect_ratio=increase,crop=1080:{HALF},gblur=sigma=30,eq=brightness=-0.15[iA{k}];[ib{k}]scale=-2:{HALF-40}:flags=lanczos[iB{k}];[iA{k}][iB{k}]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p[t{k}]")
            fg.append(f"[t{k}][fb{k}]vstack[v{k}]")
        if m=="full":
            j=inp(["-ss",f"{s0:.3f}","-t",f"{b-a+0.4:.3f}","-i",f"{D}/ref.mp4"])
            fg.append(f"[{j}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale=-2:1920:flags=lanczos,crop=1080:1920,unsharp=7:7:0.8,eq=saturation=1.05,setsar=1,format=yuv420p[v{k}]")
        if m=="card":
            fg.append(f"color=c=0xFAFAF8:s=1080x1920:r={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p[v{k}]")
        if m=="face2":
            j=inp(["-i",f"{D}/IMG_9765.MOV"])
            fg.append(f"[{j}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{TM},scale=1080:1920:flags=lanczos,{GR},setsar=1,format=yuv420p[v{k}]")
        if m=="end":
            j=inp(["-ss","76.3","-i",f"{D}/ref.mp4"])
            fg.append(f"[{j}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale=-2:1920:flags=lanczos,crop=1080:1920,unsharp=7:7:0.8,setsar=1,format=yuv420p[v{k}]")
        labs.append(f"[v{k}]")
    fg.append("".join(labs)+f"concat=n={len(labs)}:v=1:a=0,format=yuv420p[v]")
    run(ins+["-filter_complex",";".join(fg),"-map","[v]","-c:v","libx264","-crf","16","-preset","fast",base])
# voz (reaproveita a limpeza da v1) + efeitos + trilha
voz=f"{B}/voz.wav"
if not os.path.exists(voz):
    raw=f"{B}/voz_raw.wav"
    run(["-i",f"{D}/IMG_9783.MOV","-i",f"{D}/IMG_9765.MOV","-filter_complex",
         f"[0:a]atrim=0:{A_END},asetpts=PTS-STARTPTS,afade=t=out:st={A_END-0.04}:d=0.04[a];[1:a]atrim=0:{B_DUR},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={B_DUR-0.15}:d=0.15[b];[a][b]concat=n=2:v=0:a=1[o]",
         "-map","[o]","-ac","1","-ar","48000",raw])
    import noisereduce as nr
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",raw,"-f","f32le","-ac","1","-ar","48000","-"],capture_output=True).stdout,np.float32).copy()
    e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(480)/480,"same")[::480])+1e-7); idx=np.where(e<=np.percentile(e,12))[0]
    noise=np.concatenate([x[i*480:(i+1)*480] for i in idx])
    y=nr.reduce_noise(y=x,sr=48000,y_noise=noise,stationary=True,prop_decrease=0.7,n_fft=2048,freq_mask_smooth_hz=500,time_mask_smooth_ms=50).astype(np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s24le",voz],input=y.tobytes(),check=True)
SR=48000; nS=int((T+1)*SR); fx=np.zeros(nS); rng=np.random.default_rng(2)
def put(sig,t,g):
    i=int(t*SR); sig=sig[:nS-i]; fx[i:i+len(sig)]+=sig*g
def whoosh(L=0.3):
    L=int(L*SR); w=rng.standard_normal(L); sp=np.fft.rfft(w); f=np.fft.rfftfreq(L,1/SR); w=np.fft.irfft(sp*np.exp(-((f-2400)/1700)**2),L)
    return w*np.sin(np.linspace(0,np.pi,L))**2/np.abs(w).max()
for a,b,*_ in BL[1:]: put(whoosh(),a-0.12,0.12)
sfx=f"{B}/sfx.wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s16le",sfx],input=fx.astype(np.float32).tobytes(),check=True)
mus=f"{B}/music.wav"
subprocess.run(["python3","-I",f"{S}/v3/beat.py",mus,f"{T:.3f}","0","0",f"{END:.3f}"],check=True)
VC=("highpass=f=90,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=2.5,equalizer=f=6500:t=q:w=1.0:g=1.2,deesser=i=0.2,"
    "acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2,loudnorm=I=-14:TP=-2:LRA=6,aresample=48000,aformat=channel_layouts=mono")
fgc=[f"[0:v]format=yuv420p[bv]",f"[1:v]format=yuva420p[ov]",
     f"[bv][ov]overlay=0:0:eof_action=pass,ass={assf}:fontsdir={FT},format=yuv420p[vo]",
     f"[2:a]{VC},apad=whole_dur={T:.3f},aformat=channel_layouts=stereo,asplit[vz][key]",
     f"[3:a]volume=0.20,aformat=channel_layouts=stereo[mu]",
     "[mu][key]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=400[md]",
     "[4:a]aformat=channel_layouts=stereo[fx]",
     f"[vz][md][fx]amix=inputs=3:duration=first:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T-0.8:.3f}:d=0.8,loudnorm=I=-13:TP=-1.2:LRA=8,alimiter=limit=0.9[ao]"]
run(["-i",base,"-i",ov,"-i",voz,"-i",mus,"-i",sfx,"-filter_complex",";".join(fgc),"-map","[vo]","-map","[ao]","-t",f"{T:.3f}",
     "-c:v","libx264","-preset","medium","-crf","18","-maxrate","10M","-bufsize","20M","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{B}/final.mp4"])
print("ok",round(END,2),round(T,2))
