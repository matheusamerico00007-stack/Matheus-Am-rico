# URGÊNCIA + PROVA SOCIAL – View Estoril: movimento real no decorado + filme oficial + sua fala (1.1x no final)
import sys, os, subprocess, json, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eng; eng.SPEED=1.0
from eng import *
import numpy as np
S=sys.argv[1]; D=f"{S}/ur"; REF=f"{S}/an/ref.mp4"; B=f"{D}/build"; os.makedirs(B,exist_ok=True); FT=f"{S}/fonts/ttf"
def BB(s): return ImageFont.truetype(f"{FT}/bebas-neue-400.ttf",s)
def UB(w,s): return ImageFont.truetype(f"{FT}/unbounded-{w}.ttf",s)
def MS(w,s): return ImageFont.truetype(f"{FT}/montserrat-{w}.ttf",s)
WH=(255,255,255); BL=(92,184,255); INK=(14,18,26); RED=(255,60,60); Y=(255,214,0)
SPK=f"{D}/IMG_9842.MOV"; END=46.95; ENDC=2.4; T=END+ENDC; HALF=960
# (início, fim, modo, fonte, t0_fonte, crop_y_topo)
BL_=[(0.00,4.00,"full","m2",0.0,0),
     (4.00,9.70,"split","m1",8.3,600),
     (9.70,12.50,"split","ref",27.2,0),
     (12.50,17.30,"card",None,0,0),
     (17.30,23.00,"own",None,17.30,0),
     (23.00,28.05,"full","ref",52.0,0),
     (28.05,29.40,"own",None,28.05,0),
     (29.40,30.30,"full","ref",37.0,0),
     (30.30,31.10,"full","ref",33.0,0),
     (31.10,33.80,"own",None,31.10,0),
     (33.80,40.00,"split","m3",8.0,600),
     (40.00,END,"face",None,40.0,0),
     (END,T,"end",None,0,0)]
def mode_at(t):
    for a,b,m,*_ in BL_:
        if a<=t<b: return m
    return "end"
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pop(t,t0,d=0.28): u=(t-t0)/d; return (1.3-0.3*ease_out_back(min(1,max(0,u)))), min(1,max(0,u*3))
def fade(t,t0,t1,fi=0.2,fo=0.2): return ease((t-t0)/fi)*(1-ease((t-(t1-fo))/fo))
def stroke(d,xy,s,f,col,a,anchor="mm",sw=6):
    if a>0: d.text(xy,s,font=f,fill=col+(int(255*a),),anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0,int(230*a)))
els=[]; NOCAP=[]
# selo "movimento real"
def live(cv,t,t0,t1,label,y=110):
    a=fade(t,t0,t1,0.2,0.15)
    if a<=0: return
    f=UB(700,26); d=ImageDraw.Draw(cv); tw=d.textlength(label,font=f)
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rounded_rectangle((60,y-32,60+tw+92,y+32),32,fill=(10,12,18,int(215*a)))
    if int(t*2.5)%2==0: dp.ellipse((82,y-11,104,y+11),fill=RED+(int(255*a),))
    dp.text((120,y),label,font=f,fill=WH+(int(255*a),),anchor="lm"); cv.alpha_composite(p)
els.append(Func(lambda cv,t: live(cv,t,0,4.0,"MOVIMENTO REAL · SÁBADO"),0,4.0))
els.append(Func(lambda cv,t: live(cv,t,4.0,9.7,"HOJE NO DECORADO"),4.0,9.7))
els.append(Func(lambda cv,t: live(cv,t,33.8,40.0,"HOJE NO DECORADO"),33.8,40.0))
def filaband(cv,t):
    a=fade(t,4.0,9.7,0.15,0.15)
    if a<=0: return
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rectangle((0,826,W,912),fill=(8,10,16,int(235*a)))
    dp.rectangle((0,826,14,912),fill=Y+(int(255*a),))
    if int(t*2.5)%2==0: dp.ellipse((44,858,66,880),fill=RED+(int(255*a),))
    dp.text((84,869),"FILA PRA COMPRAR · HOJE",font=BB(64),fill=WH+(int(255*a),),anchor="lm")
    cv.alpha_composite(p)
els.append(Func(filaband,4.0,9.7))
# gancho
def gancho(cv,t):
    d=ImageDraw.Draw(cv); a=1-ease((t-3.8)/0.2)
    sc,aa=pop(t,0.1); stroke(d,(540,860),"+200",BB(int(330*sc)),Y,aa*a,sw=10)
    sc,aa=pop(t,1.6); stroke(d,(540,1060),"UNIDADES VENDIDAS",BB(int(118*sc)),WH,aa*a,sw=7)
    sc,aa=pop(t,2.2); stroke(d,(540,1180),"EM MENOS DE 6 HORAS",BB(int(104*sc)),Y,aa*a,sw=7)
els.append(Func(gancho,0,4.0)); NOCAP.append((0,4.0))
# títulos/kickers por bloco
def tag(cv,t,t0,t1,s,y=150):
    a=fade(t,t0,t1,0.2,0.15)
    if a<=0: return
    dx=int((1-ease((t-t0)/0.3))*-40); X=70+dx; f=BB(86); tw=ImageDraw.Draw(cv).textlength(s,font=f)
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rectangle((X,y-50,X+tw+44,y+50),fill=(8,12,20,int(200*a))); dp.rectangle((X,y-50,X+10,y+50),fill=BL+(int(255*a),))
    dp.text((X+28,y),s,font=f,fill=WH+(int(255*a),),anchor="lm"); cv.alpha_composite(p)
for t0,t1,s,y in ((5.18,9.7,"PREÇO + LOCALIZAÇÃO",HALF+90),(9.7,12.5,"2 E 3 QUARTOS",150),(17.92,19.86,"OLHA ESSE LAZER",300),(19.86,23.0,"A MAGNITUDE DO PRÉDIO",300),
                  (23.0,28.05,"LOCALIZAÇÃO",300),(28.05,29.40,"COMPLETÍSSIMO",300),(29.40,30.30,"QUADRA DE AREIA",300),(30.30,31.10,"PISCINA",300),(31.10,32.0,"SALÃO DE JOGOS",300),(32.0,33.8,"SALÃO DE FESTAS",300)):
    els.append(Func(lambda cv,t,t0=t0,t1=t1,s=s,y=y: tag(cv,t,t0,t1,s,y),t0,t1))
def chips(cv,t):
    for k,(s,ts) in enumerate((("BH SHOPPING",24.16),("BURITIS",25.48),("UNI-BH · 10 MIN A PÉ",26.48))):
        if t<ts: continue
        sc,a=pop(t,ts); a*=1-ease((t-27.85)/0.2); f=BB(int(70*sc)); d=ImageDraw.Draw(cv); bb=d.textbbox((540,1180+k*120),s,font=f,anchor="mm")
        p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p); dp.rounded_rectangle((bb[0]-30,bb[1]-16,bb[2]+30,bb[3]+16),16,fill=WH+(int(245*a),))
        dp.text((540,1180+k*120),s,font=f,fill=INK+(int(255*a),),anchor="mm"); cv.alpha_composite(p)
els.append(Func(chips,24.16,28.05))
# cartão de preço
def card(cv,t):
    t0,t1=12.50,17.30; u=t-t0
    lay=Image.new("RGBA",(W,H),(250,250,248,255)); d=ImageDraw.Draw(lay)
    def sp(xy,s,f,c,tr=0.3):
        ws=[d.textlength(ch,font=f) for ch in s]; tw=sum(ws)+tr*f.size*(len(s)-1); x=xy[0]-tw/2
        for ch,w in zip(s,ws): d.text((x,xy[1]),ch,font=f,fill=c,anchor="lm"); x+=w+tr*f.size
    sp((540,640),"VIEW ESTORIL · BURITIS",UB(700,28),INK+(int(255*ease(u/0.3)),))
    sp((540,705),"A PARTIR DE",UB(500,22),(40,110,190,int(255*ease((u-0.2)/0.3))),0.35)
    v=int(320+100*ease((u-0.4)/0.9)); a=ease((u-0.4)/0.3)
    d.text((540,830),f"R$ {v} MIL",font=BB(220),fill=INK+(int(255*a),),anchor="mm")
    if t>=14.64:
        sc,aa=pop(t,14.64,0.3)
        d.rounded_rectangle((170,970,910,1080),55,fill=(40,110,190,int(255*aa))); d.text((540,1025),"ATÉ 100% FINANCIADO*",font=BB(int(84*sc)),fill=WH+(int(255*aa),),anchor="mm")
    d.text((540,1150),"2 E 3 QUARTOS",font=UB(600,34),fill=INK+(int(255*ease((u-1.0)/0.3)),),anchor="mm")
    d.text((540,1860),"*Conforme análise de crédito e unidade.",font=MS(500,22),fill=(150,154,160,int(255*ease((u-2.1)/0.3))),anchor="mm")
    a0=ease(u/0.15)*(1-ease((t-(t1-0.12))/0.12)); lay.putalpha(lay.getchannel("A").point(lambda x:int(x*a0)))
    cv.alpha_composite(lay)
els.append(Func(card,12.50,17.30)); NOCAP.append((12.50,17.30))
# urgência final
def urg(cv,t):
    d=ImageDraw.Draw(cv)
    if 34.26<=t<40.0:
        sc,a=pop(t,34.26); a*=1-ease((t-39.8)/0.2)
        stroke(d,(540,HALF-130),"NUNCA MAIS",BB(int(110*sc)),WH,a,sw=7)
    if t>=43.14:
        sc,a=pop(t,43.14); a*=1-ease((t-(END-0.1))/0.1)
        p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
        dp.rounded_rectangle((110,250,970,520),26,fill=(160,16,20,int(235*a)))
        dp.text((540,330),"200 UNIDADES",font=BB(int(120*sc)),fill=WH+(int(255*a),),anchor="mm")
        dp.text((540,440),"JÁ FORAM VENDIDAS",font=BB(int(84*sc)),fill=Y+(int(255*a),),anchor="mm"); cv.alpha_composite(p)
    if t>=40.66:
        sc,a=pop(t,40.66,0.3); pulse=1+0.04*math.sin(t*8); a*=1-ease((t-(END-0.1))/0.1)
        w,h=int(760*sc*pulse),int(130*sc*pulse); x=(W-w)//2; y=1330
        p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
        dp.rounded_rectangle((x,y,x+w,y+h),h//2,fill=BL+(int(250*a),)); dp.text((540,y+h/2),"AGENDE SUA VISITA AGORA",font=BB(int(70*sc*pulse)),fill=INK+(int(255*a),),anchor="mm"); cv.alpha_composite(p)
els.append(Func(urg,34.26,END))
def endc(cv,t):
    u=t-END; lay=Image.new("RGBA",(W,H),(8,9,12,int(235*ease(u/0.35)))); d=ImageDraw.Draw(lay); a=ease((u-0.15)/0.35)
    d.text((540,780),"O DECORADO",font=BB(120),fill=WH+(int(255*a),),anchor="mm")
    d.text((540,900),"ESTÁ LOTADO",font=BB(140),fill=Y+(int(255*a),),anchor="mm")
    a2=ease((u-0.6)/0.35)
    d.rounded_rectangle((200,1010,880,1120),55,fill=BL+(int(250*a2),)); d.text((540,1065),"ME CHAMA NO DIRECT",font=BB(72),fill=INK+(int(255*a2),),anchor="mm")
    d.text((540,1200),"@MATHEUSAMERICO.CORRETOR",font=UB(700,32),fill=WH+(int(255*a2),),anchor="mm")
    d.text((540,1860),"Imagens ilustrativas e do estande. Condições sujeitas a análise de crédito.",font=MS(500,20),fill=(150,154,160,int(255*a2)),anchor="mm")
    cv.alpha_composite(lay)
els.append(Func(endc,END,T))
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
# legendas
tr=json.load(open(f"{D}/tr.json"))["9842"]
FIX={"Buritins,":"Buritis,","Buritins.":"Buritis.","UniBH,":"Uni-BH,"}
WS=[[w[0],min(w[1],END),FIX.get(w[2].strip(),w[2].strip())] for s in tr for w in s["words"] if w[0]<END-0.05]
chunks=[];cur=[]
for w in WS:
    cur.append(w)
    if len(cur)>=3 or w[2][-1:] in ".,?!" or sum(len(x[2]) for x in cur)>15: chunks.append(cur); cur=[]
if cur: chunks.append(cur)
ev=[]
for i,ch in enumerate(chunks):
    st_=ch[0][0]; en=min(chunks[i+1][0][0] if i+1<len(chunks) else END, ch[-1][1]+0.4)
    if any(a<=st_+0.02<b for a,b in NOCAP): continue
    m=mode_at(st_+0.02); y={"split":HALF,"face":1560,"full":1560,"own":1560}.get(m,1560)
    txt=" ".join(x[2].rstrip(",.?!") for x in ch).upper()
    ev.append(f"Dialogue: 0,{ts(st_)},{ts(en)},Cap,,0,0,0,,{{\\an5\\pos(540,{y})\\fad(50,50)}}{txt}")
sty=["Style: Cap,Bebas Neue,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1.5,0,1,5,2,5,60,60,0,1"]
assf=f"{B}/c.ass"; open(assf,"w").write(ass_head(sty)+"\n".join(ev)+"\n")
# ---------- base (um bloco por vez) ----------
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
GR="eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.4"
SRCF={"m1":f"{D}/m1.mov","m2":f"{D}/m2.mp4","m3":f"{D}/m3.mp4","ref":REF}
base=f"{B}/base.mkv"
if not os.path.exists(base):
    parts=[]
    for k,(a,b,m,src,s0,cy) in enumerate(BL_):
        pf=f"{B}/p{k:02d}.mkv"; parts.append(pf)
        if os.path.exists(pf): continue
        n=round(b*FPS)-round(a*FPS)
        if m in ("face","own"):
            run(["-ss",f"{s0:.3f}","-t",f"{b-a+0.4:.3f}","-i",SPK,"-vf",f"fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{TM},scale=1080:1920:flags=lanczos,{GR},setsar=1,format=yuv420p","-an","-c:v","libx264","-crf","16","-preset","fast",pf])
        elif m=="full":
            sc="scale=-2:1920:flags=lanczos,crop=1080:1920,unsharp=7:7:0.8" if src=="ref" else "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:0.6"
            run(["-ss",f"{s0:.3f}","-t",f"{b-a+0.4:.3f}","-i",SRCF[src],"-vf",f"fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{sc},eq=saturation=1.06,setsar=1,format=yuv420p","-an","-c:v","libx264","-crf","16","-preset","fast",pf])
        elif m=="split":
            if src=="ref": top=f"scale=-2:{HALF}:flags=lanczos,crop=1080:{HALF},unsharp=5:5:0.6"
            else: top=f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,crop=1080:{HALF}:0:{cy},unsharp=5:5:0.5"
            run(["-ss",f"{s0:.3f}","-t",f"{b-a+0.4:.3f}","-i",SRCF[src],"-ss",f"{a:.3f}","-t",f"{b-a+0.4:.3f}","-i",SPK,"-filter_complex",
                 f"[0:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{top},eq=saturation=1.06,setsar=1,format=yuv420p[t];[1:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{TM},scale=1080:1920:flags=lanczos,{GR},crop=1080:{HALF}:0:470,setsar=1,format=yuv420p[bt];[t][bt]vstack[v]",
                 "-map","[v]","-an","-c:v","libx264","-crf","16","-preset","fast",pf])
        else:
            col="0xFAFAF8" if m=="card" else "0x08090c"
            run(["-f","lavfi","-i",f"color=c={col}:s=1080x1920:r={FPS}","-frames:v",str(n),"-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p",pf])
    open(f"{B}/list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    run(["-f","concat","-safe","0","-i",f"{B}/list.txt","-c","copy",base])
# ---------- áudio: voz limpa + burburinho real do estande nos takes de movimento ----------
voz=f"{B}/voz.wav"
if not os.path.exists(voz):
    raw=f"{B}/voz_raw.wav"; run(["-i",SPK,"-af",f"atrim=0:{END},asetpts=PTS-STARTPTS,afade=t=out:st={END-0.1}:d=0.1","-ac","1","-ar","48000",raw])
    import noisereduce as nr
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",raw,"-f","f32le","-ac","1","-ar","48000","-"],capture_output=True).stdout,np.float32).copy()
    e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(480)/480,"same")[::480])+1e-7); idx=np.where(e<=np.percentile(e,12))[0]
    noise=np.concatenate([x[i*480:(i+1)*480] for i in idx])
    y=nr.reduce_noise(y=x,sr=48000,y_noise=noise,stationary=True,prop_decrease=0.6,n_fft=2048,freq_mask_smooth_hz=500,time_mask_smooth_ms=50).astype(np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s24le",voz],input=y.tobytes(),check=True)
amb=f"{B}/amb.wav"
run(["-ss","0","-t","24","-i",f"{D}/m3.mp4","-filter_complex",
     f"[0:a]aloop=loop=2:size=1000000,atrim=0:{T:.3f},asetpts=PTS-STARTPTS,highpass=f=150,lowpass=f=6000,volume='if(lt(t,9.7)+between(t,33.8,40),1,0.0)':eval=frame,afade=t=in:d=0.3[o]","-map","[o]","-ac","2","-ar","48000",amb])
SR=48000; nS=int((T+1)*SR); fx=np.zeros(nS); rng=np.random.default_rng(7)
def put(sig,t,g):
    i=int(t*SR); sig=sig[:nS-i]; fx[i:i+len(sig)]+=sig*g
def whoosh(L=0.3):
    L=int(L*SR); w=rng.standard_normal(L); sp=np.fft.rfft(w); f=np.fft.rfftfreq(L,1/SR); w=np.fft.irfft(sp*np.exp(-((f-2300)/1600)**2),L)
    return w*np.sin(np.linspace(0,np.pi,L))**2/np.abs(w).max()
def hit():
    L=int(0.4*SR); t=np.arange(L)/SR; return np.sin(2*np.pi*(48+90*np.exp(-t*28))*t)*np.exp(-t*8)
for a,b,*_ in BL_[1:]: put(whoosh(),a-0.1,0.14)
for tt in (0.1,1.6,2.2,14.64,34.26,40.66,43.14,END): put(hit(),tt,0.4)
sfx=f"{B}/sfx.wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s16le",sfx],input=fx.astype(np.float32).tobytes(),check=True)
mus=f"{B}/music.wav"
subprocess.run(["python3","-I",f"{S}/ng/trap.py",mus,f"{T:.3f}","4.0",f"{END:.3f}"],check=True)
VC=("highpass=f=90,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=3,equalizer=f=6500:t=q:w=1.0:g=1.2,deesser=i=0.2,"
    "acompressor=threshold=-22dB:ratio=3.5:attack=8:release=180:makeup=3,loudnorm=I=-14:TP=-2:LRA=6,aresample=48000,aformat=channel_layouts=mono")
fgc=[f"[0:v]format=yuv420p[bv]",f"[1:v]format=yuva420p[ov]",
     f"[bv][ov]overlay=0:0:eof_action=pass,ass={assf}:fontsdir={FT},format=yuv420p[vo]",
     f"[2:a]{VC},apad=whole_dur={T:.3f},aformat=channel_layouts=stereo,asplit[vz][key]",
     f"[3:a]volume=0.22,aformat=channel_layouts=stereo[mu]",
     "[mu][key]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[md]",
     "[4:a]aformat=channel_layouts=stereo[fx]","[5:a]volume=0[am]",
     f"[vz][md][fx][am]amix=inputs=4:duration=first:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T-0.6:.3f}:d=0.6,loudnorm=I=-13:TP=-1.2:LRA=8,alimiter=limit=0.9[ao]"]
run(["-i",base,"-i",ov,"-i",voz,"-i",mus,"-i",sfx,"-i",amb,"-filter_complex",";".join(fgc),"-map","[vo]","-map","[ao]","-t",f"{T:.3f}",
     "-c:v","libx264","-preset","medium","-crf","18","-maxrate","10M","-bufsize","20M","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{B}/final.mp4"])
print("ok",round(END,2),round(T,2))
