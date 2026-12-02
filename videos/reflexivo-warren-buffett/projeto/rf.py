# REFLEXIVO – morte de Warren Buffett: "compre na crise" -> mercado imobiliário
import sys, os, subprocess, json, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eng; eng.SPEED=1.0
from eng import *
import numpy as np
S=sys.argv[1]; A=f"{S}/rf"; RAW=A; IMG=A; B=f"{A}/build"; os.makedirs(B,exist_ok=True)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"rf_helpers.py")).read())
PRINT=f"abs:{A}/print/cnn_crop.png"; WB=f"abs:{A}/wb/wb_bw.jpg"
# ---------- linha do tempo ----------
SEGA=[(0.0,3.85),(6.05,51.25)]; SEGB=[(0.0,18.25),(22.04,32.45)]
BSTART=sum(b-a for a,b in SEGA)+0.35
def omap(segs,start):
    def f(t):
        acc=start
        for a,b in segs:
            if a<=t<=b: return acc+t-a
            acc+=b-a
        return acc
    return f
oA=omap(SEGA,0.0); oB=omap(SEGB,BSTART)
END=BSTART+sum(b-a for a,b in SEGB)+0.12; ENDC=4.2; T=END+ENDC
print("BSTART",round(BSTART,2),"END",round(END,2),"T",round(T,2))
tr=json.load(open(f"{A}/tr.json"))
FIXW={"conhões":"canhões","Urban":"Warren","Film":"Buffett","prosperou.":"prosperou."}
def words(n,segs,o):
    out=[]
    for s in tr[n]:
        for w in s["words"]:
            if any(a<=w[0]<b for a,b in segs):
                tx=w[2].strip(); tx=FIXW.get(tx,tx)
                out.append([o(w[0]),o(min(w[1],[b for a,b in segs if a<=w[0]<b][0])),tx])
    return out
WA=words("9717",SEGA,oA); WB_=words("9728",SEGB,oB)
def veil(cv,a,amax=150):
    if a>0: cv.alpha_composite(Image.new("RGBA",(W,H),(6,6,8,int(amax*a))))
def top_text(t0,t1,lines,y=300):
    """linhas: (texto, fonte, cor, atraso) — texto elegante no topo, sobre leve sombra"""
    def fn(cv,t):
        a=ease((t-t0)/0.5)*(1-ease((t-(t1-0.35))/0.35)); d=ImageDraw.Draw(cv)
        if a<=0: return
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lay).rectangle((0,y-120,W,y+60+90*len(lines)),fill=(0,0,0,int(90*a))); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(60)))
        gold_line(d,540,y-40,140,ease((t-t0)/0.6),a)
        for k,(tx,f,col,dl) in enumerate(lines):
            aa=ease((t-t0-dl)/0.45)*a
            if f[0]=="sp": spaced(d,(540,y+k*88),tx,F(f[1],f[2]),col,aa,0.3)
            else: shadow_text(cv,(540,y+k*88),tx,F(f[0],f[1]),col,aa)
    return Func(fn,t0,t1)
els=[]
# 1) a notícia: rosto em P&B + print real da CNN Brasil
def noticia(cv,t):
    t0,t1=0.35,3.85; a=ease((t-t0)/0.45)*(1-ease((t-(t1-0.3))/0.3))
    if a<=0: return
    veil(cv,a,140)
    im=load(PRINT); iw,ih=im.size; s=900/iw; sc=s*(0.97+0.03*ease((t-t0)/3.0))
    c=im.resize((int(iw*sc),int(ih*sc)),Image.LANCZOS).convert("RGBA")
    m=Image.new("L",c.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,c.width-1,c.height-1),18,fill=255); c.putalpha(m)
    x=(W-c.width)//2; y=640-c.height//2+int((1-ease((t-t0)/0.6))*40)
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x+6,y+18,x+c.width+6,y+c.height+18),20,fill=(0,0,0,int(170*a))); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    if a<1: c.putalpha(c.getchannel("A").point(lambda v:int(v*a)))
    cv.alpha_composite(c,(x,y))
    d=ImageDraw.Draw(cv); aa=ease((t-1.2)/0.5)*a
    spaced(d,(540,y+c.height+70),"WARREN BUFFETT",F("med",34),IVORY,aa,0.32)
    d.text((540,y+c.height+130),"1930 – 2026",font=F("serif_i",48),fill=CH+(int(255*aa),),anchor="mm")
els.append(Func(noticia,0.35,3.85))
# 2) a máxima dos canhões (com a autoria correta)
def canhoes(lay,t):
    t0=3.85; d=ImageDraw.Draw(lay)
    l1="“Compre ao som"; l2="dos canhões,"; l3="venda ao som"; l4="dos violinos.”"
    for k,(tx,dl,col) in enumerate(((l1,0.25,IVORY),(l2,0.9,IVORY),(l3,2.3,IVORY),(l4,2.9,CH))):
        a=ease((t-t0-dl)/0.5); dy=int((1-a)*18)
        shadow_text(lay,(540,700+k*120+dy),tx,F("serif_i",92),col,a,blur=6)
    aa=ease((t-t0-3.3)/0.5)
    gold_line(d,540,1230,120,aa,aa)
    d.text((540,1280),"máxima atribuída a Nathan Rothschild,",font=F("serif_i",34),fill=(190,184,174,int(255*aa)),anchor="mm")
    d.text((540,1325),"que resume a filosofia de Buffett",font=F("serif_i",34),fill=(190,184,174,int(255*aa)),anchor="mm")
els.append(Dark(3.85,oA(10.40),fi=0.35,fo=0.4,fn=canhoes))
# 3) compre na crise / venda no tempo bom
els.append(top_text(oA(12.5),oA(16.85),[("COMPRE NA CRISE",("sp","med",40),WHITE,0.0),("venda no tempo bom",("serif_i",62),CH,oA(14.95)-oA(12.5))]))
# 4) mesmo caminho, mesmo resultado
els.append(top_text(oA(21.0),oA(26.05),[("O MESMO CAMINHO DE TODOS",("sp","med",36),WHITE,0.0),("leva ao resultado de todos",("serif_i",58),CH,1.6)]))
els.append(top_text(oA(26.2),oA(33.1),[("A PROSPERIDADE NÃO ESTÁ NA MASSA",("sp","med",32),WHITE,0.0),("está no risco",("serif_i",68),CH,oA(31.2)-oA(26.2))]))
# 5) contramão: multidão para um lado, um ponto dourado para o outro
random.seed(4)
CROWD=[(random.random()*W*1.4-200,random.uniform(520,1250),random.uniform(80,140),random.uniform(5,9)) for _ in range(140)]
def contramao(lay,t):
    t0=oA(33.18); u=t-t0; d=ImageDraw.Draw(lay)
    spaced(d,(540,330),"ONDE AS PESSOAS NÃO ESTÃO OLHANDO",F("med",30),GREY,ease(u/0.5),0.28)
    for (x,y,sp,r) in CROWD:
        xx=(x+u*sp)%(W*1.4)-200
        d.ellipse((xx-r,y-r,xx+r,y+r),fill=(150,146,140,int(150*ease(u/0.6))))
    # o ponto dourado vai na contramão e sobe para a luz
    gx=900-min(1,u/6.5)*700; gy=1060-ease((u-4.5)/4.0)*560
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((gx-40,gy-40,gx+40,gy+40),fill=CH+(160,)); lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    d.ellipse((gx-14,gy-14,gx+14,gy+14),fill=CH+(255,))
    if u>4.6:
        a=ease((u-4.6)/0.8); lg=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lg).ellipse((200-170,500-170,200+170,500+170),fill=CH+(int(90*a),)); lay.alpha_composite(lg.filter(ImageFilter.GaussianBlur(70)))
    shadow_text(lay,(540,1380),"na contramão,",F("serif_i",66),IVORY,ease((t-oA(36.9))/0.5),blur=6)
    shadow_text(lay,(540,1470),"onde a maioria não chega",F("serif_i",58),CH,ease((t-oA(40.2))/0.5),blur=6)
els.append(Dark(oA(33.18),oA(43.62),fi=0.4,fo=0.4,fn=contramao))
# 6) a frase de Buffett (real), com retrato
def wbquote(lay,t):
    t0=oA(43.62); u=t-t0; d=ImageDraw.Draw(lay)
    im=load(WB).convert("L").convert("RGB"); iw,ih=im.size; s=560/iw*(1+0.03*min(1,u/7))
    c=im.resize((int(iw*s),int(ih*s)),Image.LANCZOS).convert("RGBA")
    m=Image.new("L",c.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,c.width-1,c.height-1),16,fill=255); c.putalpha(m)
    a=ease(u/0.6); c.putalpha(c.getchannel("A").point(lambda v:int(v*a)))
    lay.alpha_composite(c,((W-c.width)//2,200))
    ImageDraw.Draw(lay).rounded_rectangle(((W-c.width)//2,200,(W+c.width)//2,200+c.height),16,outline=CH+(int(140*a),),width=2)
    y0=200+int(ih*560/iw)+90
    q=["“Tenha medo quando os outros","são gananciosos, e seja","ganancioso quando os","outros têm medo.”"]
    for k,tx in enumerate(q):
        aa=ease((u-0.6-k*0.5)/0.5); shadow_text(lay,(540,y0+k*76),tx,F("serif_i",58),IVORY if k<3 else CH,aa,blur=6)
    aa=ease((u-2.8)/0.5); gold_line(d,540,y0+4*76+20,110,aa,aa)
    spaced(d,(540,y0+4*76+66),"WARREN BUFFETT",F("med",30),CH,aa,0.32)
    d.text((540,1880),"Foto: Mark Hirschey · CC BY-SA 2.0",font=F("med",20),fill=(170,166,160,int(170*a)),anchor="mm")
els.append(Dark(oA(43.62),BSTART,fi=0.4,fo=0.35,fn=wbquote))
# 7) mercado imobiliário
els.append(top_text(oB(0.0)+0.1,oB(5.1),[("E NA CRISE, ONDE INVESTIR?",("sp","med",36),WHITE,0.0),("mercado imobiliário",("serif_i",72),CH,oB(3.54)-oB(0.0))]))
els.append(top_text(oB(9.28),oB(13.9),[("NA CRISE NINGUÉM SABE O QUE VEM",("sp","med",30),WHITE,0.0),("mas uma coisa é certa",("serif_i",60),CH,oB(11.6)-oB(9.28))]))
HOUSE=[(330,1000),(330,760),(540,580),(750,760),(750,1000),(330,1000)]; DOOR=[(490,1000),(490,880),(590,880),(590,1000)]
def teto(lay,t):
    t0=oB(14.02); u=t-t0
    def segs(f):
        out=[partial_pts(HOUSE,f)]
        if f>0.8: out.append(partial_pts(DOOR,(f-0.8)/0.2))
        return out
    lg=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lg)
    for sg in segs(ease(u/1.6)):
        if len(sg)>1: dl.line(sg,fill=CH+(255,),width=18,joint="curve")
    lay.alpha_composite(lg.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(lay)
    for sg in segs(ease(u/1.6)):
        if len(sg)>1: d.line(sg,fill=(255,248,232,255),width=6,joint="curve")
    shadow_text(lay,(540,1180),"todo ser humano",F("serif_i",62),IVORY,ease((u-0.8)/0.5),blur=6)
    shadow_text(lay,(540,1270),"precisa de um teto",F("serif_i",66),CH,ease((u-1.6)/0.5),blur=6)
def partial_pts(pts,f):
    L=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)]; tot=sum(L); goal=tot*max(0,min(1,f)); out=[pts[0]]; acc=0
    for i,l in enumerate(L):
        if acc+l>=goal:
            uu=(goal-acc)/l if l else 0; out.append((pts[i][0]+(pts[i+1][0]-pts[i][0])*uu,pts[i][1]+(pts[i+1][1]-pts[i][1])*uu)); return out
        out.append(pts[i+1]); acc+=l
    return out
els.append(Dark(oB(14.02),oB(18.2),fi=0.4,fo=0.35,fn=teto))
els.append(top_text(oB(22.04)+0.05,oB(25.9),[("COMPRE NOS TROVÕES",("sp","med",38),WHITE,0.0),("venda nos violinos",("serif_i",64),CH,1.6)]))
els.append(top_text(oB(26.04),oB(28.7),[("COMPRE AGORA",("sp","med",40),WHITE,0.0),("venda nos próximos anos",("serif_i",58),CH,0.9)]))
# 8) homenagem final: retrato em P&B
els.append(ImgCard(WB,oB(29.6),END,label="WARREN BUFFETT",sub="1930 – 2026",fi=0.5,fo=0.0,maxh=1050,cy=760))
def credit2(cv,t):
    a=ease((t-oB(29.6))/0.5)
    if a>0: ImageDraw.Draw(cv).text((540,1880),"Foto: Mark Hirschey · CC BY-SA 2.0",font=F("med",20),fill=(200,196,190,int(170*a)),anchor="mm")
els.append(Func(credit2,oB(29.6),END))
# cartela final
def endcard(lay,t):
    u=t-END; d=ImageDraw.Draw(lay)
    shadow_text(lay,(540,760),"Riscos conscientes",F("serif_i",76),IVORY,ease(u/0.6),blur=6)
    shadow_text(lay,(540,850),"te levam a resultados",F("serif_i",76),IVORY,ease((u-0.3)/0.6),blur=6)
    shadow_text(lay,(540,940),"inesperados.",F("serif_i",76),CH,ease((u-0.6)/0.6),blur=6)
    a=ease((u-1.4)/0.5); gold_line(d,540,1040,140,a,a)
    spaced(d,(540,1100),"IN MEMORIAM · WARREN BUFFETT",F("med",28),GREY,a,0.3)
    a2=ease((u-2.0)/0.5)
    if a2>0:
        d.rounded_rectangle((330,1200,750,1290),45,outline=CH+(int(255*a2),),width=3)
        spaced(d,(540,1245),"ME CHAMA NO DIRECT",F("med",28),IVORY,a2,0.25)
els.append(Dark(END,T,fi=0.45,fo=0,fn=endcard))
# cartões seguidos: sem sobreposição
cards=[e for e in els if isinstance(e,ImgCard)]
if os.environ.get("PREVIEW"):
    for t in [float(x) for x in os.environ["PREVIEW"].split(",")]:
        cv=Image.new("RGBA",(W,H),(70,80,90,255))
        for e in els:
            if getattr(e,"t0",0)<=t<getattr(e,"t1",T): e.draw(cv,t)
        cv.convert("RGB").resize((270,480)).save(f"{B}/pv_{t:06.2f}.png")
    sys.exit()
ov=f"{B}/overlay.mov"
if not os.path.exists(ov): render_overlay(els,T,ov)
# legendas
st=["Style: Cap,Inter SemiBold,54,&H00F3EDE4,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,0.5,0,1,2.4,1.5,2,90,90,250,1"]
ev=word_captions(WA,"Cap","&H84B8D6&",BSTART-0.3,maxw=4,maxc=24,upper=False,phrase=True)+word_captions(WB_,"Cap","&H84B8D6&",END,maxw=4,maxc=24,upper=False,phrase=True)
assf=f"{B}/c.ass"; open(assf,"w").write(ass_head(st)+"\n".join(ev)+"\n")
# base: P&B no começo, a cor volta com "compre na crise / venda no tempo bom"
SHOTS=[("9717",0.0,0.0,3.85),("9717",3.85,6.05,BSTART-3.85),("9728",BSTART,0.0,18.25),("9728",BSTART+18.25,22.04,END-0.12-(BSTART+18.25))]
base=f"{B}/base.mkv"
if not os.path.exists(base):
    ins=[];fg=[];labs=[];cur=0.0;segs=[]
    for n,o0,s0,d in SHOTS:
        if o0>cur+1e-3: segs.append(("black",cur,o0-cur))
        segs.append((n,s0,d)); cur=o0+d
    segs.append(("black",cur,T-cur))
    GR="eq=contrast=1.03:saturation=1.0:gamma=1.0,colorbalance=rs=-0.01:bs=0.01:rh=0.02:bh=-0.01,vignette=PI/4.5"
    TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
    for k,sg in enumerate(segs):
        if sg[0]=="black":
            nf=round(sg[2]*FPS); fg.append(f"color=c=0x09090b:s=1080x1920:r={FPS},trim=end_frame={nf},setpts=PTS-STARTPTS,format=yuv420p[v{k}]")
        else:
            n,s0,d=sg; nf=round(d*FPS); ins+=["-ss",f"{s0:.3f}","-t",f"{d+0.5:.3f}","-i",f"{RAW}/IMG_{n}.MOV"]; i=len(ins)//6-1
            fg.append(f"[{i}:v]fps={FPS},trim=end_frame={nf},setpts=PTS-STARTPTS,{TM},scale=1144:2034:flags=lanczos,crop=1080:1920,{GR},format=yuv420p[v{k}]")
        labs.append(f"[v{k}]")
    s0=oA(12.6); s1=oA(15.6)
    fg.append("".join(labs)+f"concat=n={len(segs)}:v=1:a=0,hue=s='min(1,max(0,(t-{s0:.2f})/{s1-s0:.2f}))'[v]")
    run(ins+["-filter_complex",";".join(fg),"-map","[v]","-c:v","libx264","-crf","16","-preset","fast",base])
# áudio: vozes limpas (redução de ruído) + trilha reflexiva
VC=("highpass=f=110:poles=2,lowpass=f=11000,agate=threshold=0.02:ratio=2.5:attack=4:release=220:range=0.2:knee=4,"
    "equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=7000:t=q:w=1.0:g=1,deesser=i=0.2,"
    "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,aformat=channel_layouts=mono")
mus=f"{B}/music.wav"
subprocess.run(["python3","-I",f"{A}/music_reflect.py",mus,f"{T:.3f}",f"{BSTART:.3f}",f"{oB(14.0):.3f}",f"{END:.3f}"],check=True)
fgc=[f"[0:v]format=yuv420p[bv]",f"[1:v]format=yuva420p[ov]",
     f"[bv][ov]overlay=0:0:eof_action=pass,ass={assf}:fontsdir=/usr/share/fonts,fade=t=in:d=0.5,format=yuv420p[vo]",
     f"[2:a]{VC},apad=whole_dur={T:.3f}[va]",f"[3:a]{VC},adelay=delays={int(BSTART*1000)}:all=1,apad=whole_dur={T:.3f}[vb]",
     "[va][vb]amix=inputs=2:normalize=0:duration=longest,aformat=channel_layouts=stereo,asplit[vz][key]",
     "[4:a]volume=0.20,aformat=channel_layouts=stereo[mu]",
     "[mu][key]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=700[md]",
     f"[vz][md]amix=inputs=2:duration=longest:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T-1.4:.3f}:d=1.4,loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.89[ao]"]
run(["-i",base,"-i",ov,"-i",f"{A}/nr/v9717_A.wav","-i",f"{A}/nr/v9728_A.wav","-i",mus,"-filter_complex",";".join(fgc),"-map","[vo]","-map","[ao]","-t",f"{T:.3f}",
     "-c:v","libx264","-preset","medium","-crf","18","-maxrate","10M","-bufsize","20M","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{B}/final.mp4"])
light(f"{B}/final.mp4",f"{B}/final_leve.mp4")
print("ok",round(END,2),round(T,2))
