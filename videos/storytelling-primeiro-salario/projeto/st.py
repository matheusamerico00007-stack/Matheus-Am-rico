# STORYTELLING – "O que você faria com seu primeiro salário?" (Alta Vista do Palmares) – flashback 2021 x hoje
import sys, os, subprocess, json, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eng; eng.SPEED=1.0
from eng import *
import numpy as np
S=sys.argv[1]; D=f"{S}/st"; SRC=f"{D}/IMG_9812.MOV"; B=f"{D}/build"; os.makedirs(B,exist_ok=True); FT=f"{S}/fonts/ttf"
def BB(s): return ImageFont.truetype(f"{FT}/bebas-neue-400.ttf",s)
def UB(w,s): return ImageFont.truetype(f"{FT}/unbounded-{w}.ttf",s)
def MS(w,s): return ImageFont.truetype(f"{FT}/montserrat-{w}.ttf",s)
SER_I="/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf"
def SI(s): return ImageFont.truetype(SER_I,s)
Y=(255,214,0); G=(46,214,120); WH=(255,255,255); RED=(255,72,72); BL=(92,184,255); INK=(16,18,24); PAPER=(250,247,238)
P=[tuple(x) for x in json.load(open(f"{D}/pieces.json"))]
OUT=[];acc=0.0
for a,b in P:
    a=round(a*FPS)/FPS; b=round(b*FPS)/FPS; OUT.append((a,b,acc)); acc+=b-a
END=acc; ENDC=2.6; T=END+ENDC
def ok(t,k=None):
    for i,(a,b,s) in enumerate(OUT):
        if (k is None or i==k) and a-1e-6<=t<=b+1e-6: return s+t-a
    raise ValueError(f"tempo {t} fora dos trechos")
FB0=OUT[1][2]; FB1=OUT[12][2]   # flashback 2021: do trecho 1 ao 11
print("END",round(END,2),"T",round(T,2),"1.1x",round(T/1.1,1))
tr=json.load(open(f"{D}/tr.json"))["9812"]; WRD=[w for s in tr for w in s["words"]]
words=[]
for a,b,s in OUT:
    for w in WRD:
        if a-0.02<=w[0]<b:
            tx=w[2].strip()
            if tx.startswith("$") and words and words[-1][2]=="R": words[-1][2]="R"+tx; words[-1][1]=s+min(w[1],b)-a; continue
            if tx.startswith(".") and words and words[-1][2][-1:].isdigit(): words[-1][2]+=tx; words[-1][1]=s+min(w[1],b)-a; continue
            words.append([s+max(w[0],a)-a,s+min(w[1],b)-a,tx])
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def pop(t,t0,d=0.28): u=(t-t0)/d; return (1.3-0.3*ease_out_back(min(1,max(0,u)))), min(1,max(0,u*3))
def fade(t,t0,t1,fi=0.2,fo=0.2): return ease((t-t0)/fi)*(1-ease((t-(t1-fo))/fo))
def stroke_text(d,xy,s,f,col,a,anchor="mm",sw=6):
    if a>0: d.text(xy,s,font=f,fill=col+(int(255*a),),anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0,int(230*a)))
def panel(cv,box,a,fill=(10,12,18),alpha=225,outline=None,r=30):
    p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
    dp.rounded_rectangle(box,r,fill=fill+(int(alpha*a),),outline=(outline+(int(255*a),) if outline else None),width=4); cv.alpha_composite(p); return ImageDraw.Draw(cv)
els=[]; NOCAP=[]
# ---------- 0) gancho ----------
def gancho(cv,t):
    t1=OUT[1][2]; a=fade(t,0,t1,0.1,0.15); d=ImageDraw.Draw(cv)
    for k,(s,col,sz,t0) in enumerate((("O QUE VOCÊ FARIA",WH,120,0.05),("COM O SEU",WH,120,0.5),("PRIMEIRO SALÁRIO?",Y,132,1.1))):
        sc,aa=pop(t,t0); stroke_text(d,(540,1150+k*125),s,BB(int(sz*sc)),col,aa*a,sw=7)
els.append(Func(gancho,0,OUT[1][2])); NOCAP.append((0,OUT[1][2]))
# ---------- flashback: carimbo REC 2021 ----------
def rec(cv,t):
    a=fade(t,FB0,FB1,0.3,0.2); d=ImageDraw.Draw(cv)
    if a<=0: return
    if int(t*2)%2==0: d.ellipse((70,90,100,120),fill=RED+(int(255*a),))
    d.text((116,105),"REC",font=UB(700,30),fill=WH+(int(230*a),),anchor="lm")
    d.text((W-70,105),"2021",font=UB(700,34),fill=WH+(int(230*a),),anchor="rm")
    for (x0,y0,dx,dy) in ((50,60,1,1),(W-50,60,-1,1),(50,H-60,1,-1),(W-50,H-60,-1,-1)):
        d.line((x0,y0,x0+60*dx,y0),fill=WH+(int(200*a),),width=4); d.line((x0,y0,x0,y0+60*dy),fill=WH+(int(200*a),),width=4)
els.append(Func(rec,FB0,FB1))
# 2021 + salário
def ano(cv,t):
    t0=ok(4.96,1); t1=ok(6.0,1); sc,a=pop(t,t0,0.25); a*=1-ease((t-(t1-0.2))/0.2)
    stroke_text(ImageDraw.Draw(cv),(540,1200),"2021",BB(int(300*sc)),WH,a,sw=8)
els.append(Func(ano,ok(4.96,1),ok(6.0,1)))
def salario(cv,t):
    t0=ok(6.94,1); t1=OUT[3][2]; a=fade(t,t0,t1,0.2,0.25)
    if a<=0: return
    d=panel(cv,(140,1020,940,1330),a,outline=G)
    d.text((540,1075),"1º SALÁRIO",font=UB(700,34),fill=G+(int(255*a),),anchor="mm")
    v=int(2400*ease((t-t0)/0.8)); d.text((540,1200),"R$ "+f"{v:,}".replace(",","."),font=BB(170),fill=WH+(int(255*a),),anchor="mm")
    for k,(s,ts) in enumerate((("NA MINHA MÃO",10.44),("SEM OBRIGAÇÃO",11.54))):
        tt=ok(ts,2)
        if t>=tt:
            sc,aa=pop(t,tt); aa*=a; f=UB(700,int(30*sc)); bb=d.textbbox((0,0),s,font=f); w=bb[2]-bb[0]
            x=540-(w+40)//2 if k==0 else 540-(w+40)//2
            pp=panel(cv,(x,1360+k*80,x+w+40,1420+k*80),aa,fill=G,alpha=245,r=18); pp.text((540,1390+k*80),s,font=f,fill=INK+(int(255*aa),),anchor="mm")
els.append(Func(salario,ok(6.94,1),OUT[3][2]))
# folheto
def folheto(cv,t):
    t0=ok(17.06,3); t1=OUT[5][2]; u=t-t0; a=fade(t,t0,t1,0.15,0.25)
    if a<=0: return
    rot=-14*(1-ease(u/0.5))+3; dy=int(-500*(1-ease(u/0.5)))
    card=Image.new("RGBA",(760,560),(0,0,0,0)); d=ImageDraw.Draw(card)
    d.rounded_rectangle((0,0,759,559),18,fill=PAPER+(255,),outline=(220,214,200,255),width=3)
    d.rectangle((0,0,759,92),fill=(200,30,40,255)); d.text((380,48),"OPORTUNIDADE",font=BB(72),fill=WH+(255,),anchor="mm")
    lines=[("APARTAMENTO 2 QUARTOS",18.22,BB(66),INK),("NO PALMARES · BH",19.42,BB(58),(60,64,72)),("R$ 200 MIL",20.10,BB(130),(200,30,40))]
    y=150
    for s,ts,f,c in lines:
        al=ease((t-ok(ts,3))/0.25) if t>=ok(ts,3) else 0
        d.text((380,y),s,font=f,fill=c+(int(255*al),),anchor="mt"); y+=f.size+12
    if t>=ok(26.88,4):
        tt=ok(28.10,4); al=ease((t-tt)/0.3) if t>=tt else 0
        d.rounded_rectangle((150,470,610,540),35,fill=(30,140,80,int(255*al)))
        v=600 if t>=ok(29.6,4) else 999
        d.text((380,505),f"PARCELAS DE ~R$ {v}" if t>=ok(29.6,4) else "PARCELAS < R$ 1.000",font=BB(48),fill=WH+(int(255*al),),anchor="mm")
    c=card.rotate(rot,expand=True,resample=Image.BICUBIC)
    if a<1: c.putalpha(c.getchannel("A").point(lambda v:int(v*a)))
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); x=(W-c.width)//2; y0=1180-c.height//2+dy
    blk=Image.new("RGBA",c.size,(0,0,0,0)); blk.putalpha(c.getchannel("A").point(lambda v:int(v*0.5)))
    sh.alpha_composite(blk,(x+10,y0+24)); cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); cv.alpha_composite(c,(x,y0))
    ImageDraw.Draw(cv).text((540,1880),"Ilustração do folheto",font=MS(500,22),fill=(220,220,220,int(170*a)),anchor="mm")
els.append(Func(folheto,ok(17.06,3),OUT[5][2]))
# chips da visita
def chip(cv,t,t0,t1,s,y=1250,bg=Y,fg=INK,size=56):
    if not (t0<=t<t1): return
    sc,a=pop(t,t0); a*=1-ease((t-(t1-0.2))/0.2)
    f=BB(int(size*sc)); d=ImageDraw.Draw(cv); bb=d.textbbox((540,y),s,font=f,anchor="mm")
    d2=panel(cv,(bb[0]-30,bb[1]-18,bb[2]+30,bb[3]+18),a,fill=bg,alpha=245,r=16); d2.text((540,y),s,font=f,fill=fg+(int(255*a),),anchor="mm")
for s,t0,t1 in (("FUI CONHECER",ok(34.74,5),OUT[6][2]),("NEM ERA CORRETOR",ok(38.82,6),OUT[7][2]),("LEVEI MEUS PAIS",ok(44.02,7),OUT[8][2])):
    els.append(Func(lambda cv,t,s=s,t0=t0,t1=t1: chip(cv,t,t0,t1,s),t0,t1))
def conta(cv,t):
    t0=ok(47.06,8); t1=OUT[9][2]; a=fade(t,t0,t1,0.2,0.2)
    if a<=0: return
    d=panel(cv,(150,1000,930,1420),a,outline=BL)
    d.text((540,1055),"FIZEMOS A CONTA",font=UB(700,34),fill=BL+(int(255*a),),anchor="mm")
    for k,(s,ts) in enumerate((("ENTRADA",47.42),("FLUXO DE PAGAMENTO",49.44),("TUDO CERTINHO",50.84))):
        tt=ok(ts,8); al=ease((t-tt)/0.25)*a if t>=tt else 0; y=1135+k*80
        d.text((250,y),s,font=BB(60),fill=WH+(int(255*al),),anchor="lm"); d.text((830,y),"✓",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",52),fill=G+(int(255*al),),anchor="mm")
    if t>=ok(53.46,8):
        al=ease((t-ok(53.46,8))/0.3)*a; d.text((540,1385),"“Vou pensar...”",font=SI(52),fill=Y+(int(255*al),),anchor="mm")
els.append(Func(conta,ok(47.06,8),OUT[9][2]))
def bubbles(cv,t,items,t1,side_alt=True,think=False):
    for k,(s,tt) in enumerate(items):
        if t<tt: continue
        sc,a=pop(t,tt,0.25); a*=1-ease((t-(t1-0.2))/0.2)
        f=MS(800,int(44*sc)); d=ImageDraw.Draw(cv); bb=d.textbbox((0,0),s,font=f); w=bb[2]-bb[0]+60; h=96
        x=90 if (k%2==0 or not side_alt) else W-90-w; y=1000+k*120
        p=Image.new("RGBA",(W,H),(0,0,0,0)); dp=ImageDraw.Draw(p)
        fill=(255,255,255,int(245*a)) if not think else (30,34,44,int(235*a)); col=INK if not think else WH
        dp.rounded_rectangle((x,y,x+w,y+h),48,fill=fill)
        if think:
            for j,(cx,r) in enumerate(((x+40,14),(x+18,8))): dp.ellipse((cx-r,y+h+10+j*22-r,cx+r,y+h+10+j*22+r),fill=fill)
        dp.text((x+w/2,y+h/2),s,font=f,fill=col+(int(255*a),),anchor="mm"); cv.alpha_composite(p)
els.append(Func(lambda cv,t: bubbles(cv,t,[("Compra! 🏠"[:-2],ok(57.16,9)),("Vai nessa!",ok(57.9,9)),("Compra sim!",ok(58.56,9))],OUT[10][2]),ok(57.16,9),OUT[10][2]))
els.append(Func(lambda cv,t: bubbles(cv,t,[("Tô muito novo...",ok(62.62,10)),("As coisas podem mudar...",ok(64.04,10)),("Invisto em outra coisa...",ok(65.38,10))],OUT[11][2],side_alt=False,think=True),ok(62.62,10),OUT[11][2]))
def suspense(cv,t):
    t0=OUT[11][2]; t1=OUT[12][2]; a=fade(t,t0,t1,0.15,0.1)
    cv.alpha_composite(Image.new("RGBA",(W,H),(0,0,0,int(150*a))))
    sc,aa=pop(t,t0+0.05); stroke_text(ImageDraw.Draw(cv),(540,1150),"SABE O QUE ACONTECEU?",BB(int(110*sc)),WH,aa*a,sw=6)
els.append(Func(suspense,OUT[11][2],OUT[12][2])); NOCAP.append((OUT[11][2],OUT[12][2]))
# ---------- presente ----------
def hoje(cv,t):
    t0=OUT[12][2]; flash=1-ease((t-t0)/0.25)
    if flash>0: cv.alpha_composite(Image.new("RGBA",(W,H),(255,255,255,int(200*flash))))
    d=ImageDraw.Draw(cv); a=fade(t,t0,ok(76.5,12),0.2,0.2)
    if a>0:
        dp=panel(cv,(250,1020,830,1330),a,outline=WH)
        dp.text((440,1085),"2021",font=UB(700,36),fill=WH+(int(255*a),),anchor="mm"); dp.text((540,1085),"→",font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44),fill=Y+(int(255*a),),anchor="mm"); dp.text((640,1085),"HOJE",font=UB(700,36),fill=WH+(int(255*a),),anchor="mm")
        if t>=ok(71.96,12): sc,aa=pop(t,ok(71.96,12)); dp.text((540,1220),"23 ANOS",font=BB(int(150*sc)),fill=Y+(int(255*aa*a),),anchor="mm")
    if t>=ok(76.56,12):
        t2=ok(76.56,12); a2=fade(t,t2,OUT[13][2],0.2,0.2)
        dp=panel(cv,(110,1060,970,1330),a2,fill=(120,12,18),alpha=235)
        dp.text((540,1140),"MAS AINDA NÃO TENHO",font=BB(86),fill=WH+(int(255*a2),),anchor="mm")
        dp.text((540,1240),"MEU APARTAMENTO",font=BB(96),fill=WH+(int(255*a2),),anchor="mm")
els.append(Func(hoje,OUT[12][2],OUT[13][2]))
def grafico(cv,t):
    t0=OUT[13][2]; t1=ok(93.4,14); a=fade(t,t0,t1,0.25,0.25)
    if a<=0: return
    d=panel(cv,(70,880,1010,1460),a)
    d.text((540,935),"ALTA VISTA DO PALMARES · 2 QUARTOS",font=UB(600,26),fill=(190,196,206,int(255*a)),anchor="mm")
    x0,x1,yb,yt=170,910,1330,1040
    d.line((x0,yb,x1,yb),fill=(90,96,110,int(255*a)),width=3)
    f=ease((t-ok(80.84,13))/2.5); pts=[(x0+(x1-x0)*i/40, yb-40-(yb-yt-60)*((i/40)**1.6)-math.sin(i*0.9)*6) for i in range(41)]
    n=max(2,int(41*f)); d.line(pts[:n],fill=G+(int(255*a),),width=8,joint="curve")
    d.ellipse((pts[0][0]-12,pts[0][1]-12,pts[0][0]+12,pts[0][1]+12),fill=WH+(int(255*a),))
    d.text((x0,yb+45),"2021",font=UB(700,28),fill=WH+(int(255*a),),anchor="lm"); d.text((x0+10,pts[0][1]-60),"R$ 200 mil",font=BB(64),fill=WH+(int(255*a),),anchor="lm")
    d.text((x0+10,pts[0][1]-110),"parcela ~R$ 600",font=MS(700,26),fill=(190,196,206,int(255*a)),anchor="lm")
    if t>=ok(89.52,14):
        al=ease((t-ok(89.52,14))/0.3)*a; xe,ye=pts[-1]
        d.ellipse((xe-14,ye-14,xe+14,ye+14),fill=G+(int(255*al),)); d.text((x1,yb+45),"HOJE",font=UB(700,28),fill=G+(int(255*al),),anchor="rm")
        sc,aa=pop(t,ok(90.22,14)); d.text((x1-10,ye-70),"+ R$ 380 MIL",font=BB(int(84*sc)),fill=G+(int(255*aa*al),),anchor="rm")
els.append(Func(grafico,OUT[13][2],ok(93.4,14)))
def busca(cv,t):
    t0=ok(93.5,14); t1=OUT[15][2]; a=fade(t,t0,t1,0.2,0.2)
    if a<=0: return
    d=panel(cv,(80,1020,1000,1380),a,fill=(250,250,250),alpha=245)
    q="apartamento 2 quartos palmares 200 mil"; n=int(len(q)*ease((t-t0)/1.2))
    d.rounded_rectangle((120,1060,960,1150),45,outline=(200,200,205,int(255*a)),width=3)
    d.text((170,1105),"🔍"[:0]+q[:n]+("|" if int(t*3)%2==0 else ""),font=MS(600,34),fill=(40,40,48,int(255*a)),anchor="lm")
    if t>=ok(96.94,14):
        sc,aa=pop(t,ok(96.94,14)); d.text((540,1270),"NENHUM ANÚNCIO",font=BB(int(110*sc)),fill=RED+(int(255*aa*a),),anchor="mm")
els.append(Func(busca,ok(93.5,14),OUT[15][2]))
def parcela(cv,t):
    t0=ok(103.34,16); t1=OUT[18][2]; a=fade(t,t0,t1,0.2,0.25)
    if a<=0: return
    d=panel(cv,(80,960,1000,1440),a)
    d.text((300,1020),"2021",font=UB(700,34),fill=(190,196,206,int(255*a)),anchor="mm"); d.text((780,1020),"HOJE",font=UB(700,34),fill=Y+(int(255*a),),anchor="mm")
    d.line((540,990,540,1400),fill=(80,86,100,int(255*a)),width=3)
    if t>=ok(104.92,16):
        sc,aa=pop(t,ok(104.92,16)); d.text((300,1160),"R$ 600",font=BB(int(130*sc)),fill=G+(int(255*aa*a),),anchor="mm")
        d.text((300,1250),"/mês = APÊ NO PALMARES",font=MS(700,24),fill=WH+(int(255*aa*a),),anchor="mm")
    if t>=ok(109.96,17):
        sc,aa=pop(t,ok(109.96,17)); d.text((780,1160),"R$ 1.000",font=BB(int(130*sc)),fill=WH+(int(255*aa*a),),anchor="mm")
        if t>=ok(111.24,17): al=ease((t-ok(111.24,17))/0.3)*a; d.text((780,1250),"/mês = ???",font=MS(800,30),fill=RED+(int(255*al),),anchor="mm")
els.append(Func(parcela,ok(103.34,16),OUT[18][2]))
# conselho
def conselho(cv,t):
    t0=OUT[18][2]; t1=OUT[19][2]; a=fade(t,t0,t1,0.4,0.2)
    cv.alpha_composite(Image.new("RGBA",(W,H),(0,0,0,int(120*a))))
    d=ImageDraw.Draw(cv)
    if t<ok(129.6,18):
        al=ease((t-ok(121.68,18))/0.4)*a; stroke_text(d,(540,1180),"Não é conselho",SI(84),WH,al,sw=3); stroke_text(d,(540,1280),"de corretor.",SI(84),WH,al,sw=3)
    else:
        for k,s in enumerate(("É o conselho de quem","teve a oportunidade","e não fez.")):
            al=ease((t-ok(129.66,18)-k*0.6)/0.4)*a; stroke_text(d,(540,1100+k*100),s,SI(78),Y if k==2 else WH,al,sw=3)
els.append(Func(conselho,OUT[18][2],OUT[19][2])); NOCAP.append((OUT[18][2],OUT[19][2]))
def naodeixa(cv,t,t0,t1,s1="NÃO DEIXA",s2="PRA DEPOIS"):
    if not (t0<=t<t1): return
    sc,a=pop(t,t0,0.25); a*=1-ease((t-(t1-0.2))/0.2); d=ImageDraw.Draw(cv)
    stroke_text(d,(540,1140),s1,BB(int(170*sc)),WH,a,sw=8); stroke_text(d,(540,1300),s2,BB(int(170*sc)),Y,a,sw=8)
els.append(Func(lambda cv,t: naodeixa(cv,t,ok(135.48,19),ok(139.4,19)),ok(135.48,19),ok(139.4,19))); NOCAP.append((ok(135.48,19),ok(139.4,19)))
els.append(Func(lambda cv,t: chip(cv,t,ok(146.56,19),OUT[20][2],"EU TERIA COMPRADO",1250,WH,INK,72),ok(146.56,19),OUT[20][2]))
els.append(Func(lambda cv,t: chip(cv,t,ok(152.88,20),OUT[21][2],"CONSELHO DE QUEM JÁ ERROU",1250,Y,INK,64),ok(152.88,20),OUT[21][2]))
els.append(Func(lambda cv,t: naodeixa(cv,t,OUT[21][2],END+0.05,"NÃO DEIXE","PARA DEPOIS"),OUT[21][2],END+0.05)); NOCAP.append((OUT[21][2],END))
def endc(cv,t):
    u=t-END; lay=Image.new("RGBA",(W,H),(8,9,12,int(240*ease(u/0.35)))); d=ImageDraw.Draw(lay); a=ease((u-0.2)/0.4)
    d.text((540,820),"MANDA PRA QUEM",font=BB(110),fill=WH+(int(255*a),),anchor="mm")
    d.text((540,930),"PRECISA OUVIR ISSO",font=BB(110),fill=Y+(int(255*a),),anchor="mm")
    a2=ease((u-0.7)/0.4); d.text((540,1080),"@MATHEUSAMERICO.CORRETOR",font=UB(700,36),fill=WH+(int(255*a2),),anchor="mm")
    d.text((540,1140),"salva esse vídeo",font=MS(600,32),fill=(200,204,212,int(255*a2)),anchor="mm")
    cv.alpha_composite(lay)
els.append(Func(endc,END,T))
if os.environ.get("PREVIEW"):
    for t in [float(x) for x in os.environ["PREVIEW"].split(",")]:
        cv=Image.new("RGBA",(W,H),(90,100,110,255))
        for e in els:
            if getattr(e,"t0",0)<=t<getattr(e,"t1",T): e.draw(cv,t)
        cv.convert("RGB").resize((270,480)).save(f"{B}/pv_{t:06.2f}.png")
    sys.exit()
ov=f"{B}/overlay.mov"
if not os.path.exists(ov): render_overlay(els,T,ov)
# legendas palavra a palavra (fora dos momentos de título grande)
cw=[w for w in words if not any(a-0.02<=w[0]<b for a,b in NOCAP)]
st=["Style: Cap,Montserrat Black,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,6,2,2,70,70,330,1"]
ev=word_captions(cw,"Cap","&H00D6FF&",END,maxw=3,maxc=16,upper=True)
assf=f"{B}/c.ass"; open(assf,"w").write(ass_head(st)+"\n".join(ev)+"\n")
# ---------- base ----------
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
NOW="eq=contrast=1.06:saturation=1.08:gamma=0.98,unsharp=5:5:0.4"
OLD="eq=contrast=0.95:saturation=0.45:gamma=1.04,colorbalance=rs=0.10:gs=0.03:bs=-0.10:rm=0.06:bm=-0.06,noise=alls=14:allf=t,vignette=PI/3.6"
base=f"{B}/base.mkv"
if not os.path.exists(base):
    parts=[]
    for k,(a,b,s) in enumerate(OUT):
        pf=f"{B}/p{k:02d}.mkv"; parts.append(pf)
        if os.path.exists(pf): continue
        n=round((b-a)*FPS); look=OLD if 1<=k<=11 else NOW
        z=1.0 if k%2==0 else 1.10; zexpr=f"{z}+0.05*max(0,1-t/0.3)"
        run(["-ss",f"{a:.3f}","-t",f"{b-a+0.5:.3f}","-i",SRC,"-vf",f"fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,{TM},scale=w='trunc(1080*({zexpr})/2)*2':h='trunc(1920*({zexpr})/2)*2':eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.3,{look},setsar=1,format=yuv420p",
             "-an","-c:v","libx264","-crf","16","-preset","fast",pf])
    pe=f"{B}/pend.mkv"; nfe=round(ENDC*FPS)
    run(["-f","lavfi","-i",f"color=c=0x08090c:s=1080x1920:r={FPS}","-frames:v",str(nfe),"-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p",pe]); parts.append(pe)
    open(f"{B}/list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    run(["-f","concat","-safe","0","-i",f"{B}/list.txt","-c","copy",base])
# ---------- voz ----------
voz=f"{B}/voz.wav"
if not os.path.exists(voz):
    raw=f"{B}/voz_raw.wav"; p=[];l=[]
    for k,(a,b,s) in enumerate(OUT):
        p.append(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.4f}:d=0.015[a{k}]"); l.append(f"[a{k}]")
    run(["-i",SRC,"-filter_complex",";".join(p)+";"+"".join(l)+f"concat=n={len(l)}:v=0:a=1[o]","-map","[o]","-ac","1","-ar","48000",raw])
    import noisereduce as nr
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",raw,"-f","f32le","-ac","1","-ar","48000","-"],capture_output=True).stdout,np.float32).copy()
    e=20*np.log10(np.sqrt(np.convolve(x**2,np.ones(480)/480,"same")[::480])+1e-7); idx=np.where(e<=np.percentile(e,12))[0]
    noise=np.concatenate([x[i*480:(i+1)*480] for i in idx])
    y=nr.reduce_noise(y=x,sr=48000,y_noise=noise,stationary=True,prop_decrease=0.7,n_fft=2048,freq_mask_smooth_hz=500,time_mask_smooth_ms=50).astype(np.float32)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s24le",voz],input=y.tobytes(),check=True)
# ---------- efeitos ----------
SR=48000; nS=int((T+1)*SR); fx=np.zeros(nS); rng=np.random.default_rng(4)
def put(sig,t,g):
    i=int(t*SR); sig=sig[:nS-i]; fx[i:i+len(sig)]+=sig*g
def whoosh(L=0.35,fc=2000):
    L=int(L*SR); w=rng.standard_normal(L); sp=np.fft.rfft(w); f=np.fft.rfftfreq(L,1/SR); w=np.fft.irfft(sp*np.exp(-((f-fc)/1500)**2),L)
    return w*np.sin(np.linspace(0,np.pi,L))**2/np.abs(w).max()
def hit():
    L=int(0.45*SR); t=np.arange(L)/SR; return np.sin(2*np.pi*(45+90*np.exp(-t*25))*t)*np.exp(-t*7)
def kaching():
    L=int(0.9*SR); t=np.arange(L)/SR; s=np.zeros(L)
    for f0,dl in ((2637,0.0),(3520,0.07),(4186,0.12)):
        k=int(dl*SR); tt=t[:L-k]; s[k:]+=np.sin(2*np.pi*f0*tt)*np.exp(-tt*6)*0.5
    return s
def riser(dur):
    L=int(dur*SR); t=np.arange(L)/SR; w=rng.standard_normal(L); sp=np.fft.rfft(w); f=np.fft.rfftfreq(L,1/SR); w=np.fft.irfft(sp*(f>500),L)
    return w*(t/dur)**2/np.abs(w).max()
put(hit(),0.05,0.4); put(kaching(),ok(6.94,1),0.28); put(whoosh(0.5,1200),ok(17.06,3)-0.1,0.25)
for t0 in (ok(34.74,5),ok(38.82,6),ok(44.02,7),ok(47.06,8),ok(57.16,9),ok(62.62,10),ok(103.34,16),ok(146.56,19),ok(152.88,20)): put(whoosh(),t0-0.1,0.14)
put(riser(1.0),OUT[12][2]-1.0,0.18); put(hit(),OUT[11][2],0.45); put(hit(),OUT[12][2],0.5)
put(hit(),ok(90.22,14),0.4); put(hit(),ok(96.94,14),0.35); put(hit(),ok(135.48,19),0.5); put(hit(),OUT[21][2],0.5)
sfx=f"{B}/sfx.wav"; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","1","-i","-","-c:a","pcm_s16le",sfx],input=fx.astype(np.float32).tobytes(),check=True)
mus=f"{B}/music.wav"
subprocess.run(["python3","-I",f"{S}/rf/music_reflect.py",mus,f"{T:.3f}",f"{OUT[12][2]:.3f}",f"{OUT[18][2]:.3f}",f"{END:.3f}"],check=True)
VC=("highpass=f=85,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.2:g=2.5,equalizer=f=6500:t=q:w=1.0:g=1.2,deesser=i=0.2,"
    "acompressor=threshold=-22dB:ratio=3:attack=8:release=180:makeup=2,loudnorm=I=-14:TP=-2:LRA=6,aresample=48000,aformat=channel_layouts=mono")
fgc=[f"[0:v]format=yuv420p[bv]",f"[1:v]format=yuva420p[ov]",
     f"[bv][ov]overlay=0:0:eof_action=pass,ass={assf}:fontsdir={FT},format=yuv420p[vo]",
     f"[2:a]{VC},apad=whole_dur={T:.3f},aformat=channel_layouts=stereo,asplit[vz][key]",
     f"[3:a]volume=0.22,aformat=channel_layouts=stereo[mu]",
     "[mu][key]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=500[md]",
     "[4:a]aformat=channel_layouts=stereo[fx]",
     f"[vz][md][fx]amix=inputs=3:duration=first:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T-1.0:.3f}:d=1.0,loudnorm=I=-13:TP=-1.2:LRA=8,alimiter=limit=0.9[ao]"]
run(["-i",base,"-i",ov,"-i",voz,"-i",mus,"-i",sfx,"-filter_complex",";".join(fgc),"-map","[vo]","-map","[ao]","-t",f"{T:.3f}",
     "-c:v","libx264","-preset","medium","-crf","18","-maxrate","10M","-bufsize","20M","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{B}/final.mp4"])
print("ok",round(END,2),round(T,2))
