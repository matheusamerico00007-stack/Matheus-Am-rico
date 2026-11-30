# ASTRO – Funcionários/Savassi – edição alto padrão
import sys, os, subprocess, json, math, random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import eng; eng.SPEED=1.0
from eng import *
import numpy as np
S=sys.argv[1]; A=f"{S}/as"; RAW=f"{A}/raw"; IMG=f"{A}/img"; B=f"{A}/build"; os.makedirs(B,exist_ok=True)
CH=(214,184,132); IVORY=(243,237,228); WHITE=(255,255,255); INK=(10,10,12); GREY=(180,176,168)
SERIF="/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf"; SERIF_I="/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"; SERIF_B="/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
def F(name,s):
    return {"serif":lambda:ImageFont.truetype(SERIF,s),"serif_i":lambda:ImageFont.truetype(SERIF_I,s),"serif_b":lambda:ImageFont.truetype(SERIF_B,s)}.get(name,lambda:font(name,s))()
# ---------- linha do tempo (fonte -> saída) ----------
SEGA=[(0.0,12.75),(13.95,33.10)]; SEGB=[(0.0,14.66),(20.00,43.48),(46.22,53.40)]
BSTART=32.25
def oA(t):
    acc=0
    for a,b in SEGA:
        if a<=t<=b: return acc+t-a
        acc+=b-a
    return acc
def oB(t):
    acc=BSTART
    for a,b in SEGB:
        if a<=t<=b: return acc+t-a
        acc+=b-a
    return acc
END=BSTART+sum(b-a for a,b in SEGB)+0.10; ENDC=3.6; T=END+ENDC
print("END",round(END,2),"T",round(T,2))
tr=json.load(open(f"{A}/tr.json"))
def words(n,segs,o):
    out=[]
    for s in tr[n]:
        for w in s["words"]:
            if any(a<=w[0]<b for a,b in segs): out.append([o(w[0]),o(min(w[1],[b for a,b in segs if a<=w[0]<b][0])),w[2].strip()])
    return out
WA=words("9664",SEGA,oA); WB=words("9668",SEGB,oB)
# ---------- utilidades visuais ----------
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def spaced(d,xy,txt,f,col,a,track=0.25,anchor="mm"):
    if a<=0: return
    sz=f.size; ws=[d.textlength(c,font=f) for c in txt]; tw=sum(ws)+track*sz*(len(txt)-1)
    x=xy[0]-tw/2 if anchor=="mm" else xy[0]; y=xy[1]
    for c,w in zip(txt,ws):
        d.text((x,y),c,font=f,fill=col+(int(255*a),),anchor="lm"); x+=w+track*sz
def shadow_text(cv,xy,txt,f,col,a,anchor="mm",blur=10,sa=150):
    if a<=0: return
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((xy[0]+2,xy[1]+4),txt,font=f,fill=(0,0,0,int(sa*a)),anchor=anchor)
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(cv).text(xy,txt,font=f,fill=col+(int(255*a),),anchor=anchor)
def gold_line(d,cx,y,w,f,a,width=2):
    if f<=0 or a<=0: return
    h=w*f/2; d.line((cx-h,y,cx+h,y),fill=CH+(int(230*a),),width=width)
_cache={}
def load(name):
    if name not in _cache:
        p=f"{IMG}/{name}" if "." in name else f"{IMG}/{name}.png"
        if name.startswith("sv:"): p=f"{A}/sv/{name[3:]}"
        _cache[name]=Image.open(p).convert("RGB")
    return _cache[name]
_prep={}
def prep(name,maxw=960,maxh=1180,cy=820):
    k=(name,maxw,maxh)
    if k in _prep: return _prep[k]
    im=load(name); iw,ih=im.size
    # fundo: cobre a tela, desfocado e escurecido
    s=max(W/iw,H/ih); bg=im.resize((int(iw*s)+2,int(ih*s)+2),Image.BILINEAR)
    bx=(bg.width-W)//2; by=(bg.height-H)//2; bg=bg.crop((bx,by,bx+W,by+H)).filter(ImageFilter.GaussianBlur(38))
    bg=Image.blend(bg,Image.new("RGB",(W,H),(8,8,10)),0.55).convert("RGBA")
    # cartão: imagem INTEIRA, cantos arredondados, filete champanhe
    s2=min(maxw/iw,maxh/ih)*1.045; cw,chh=int(iw*s2),int(ih*s2)
    card=im.resize((cw,chh),Image.LANCZOS).convert("RGBA")
    m=Image.new("L",(cw,chh),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,chh-1),16,fill=255); card.putalpha(m)
    ImageDraw.Draw(card).rounded_rectangle((0,0,cw-1,chh-1),16,outline=CH+(150,),width=2)
    _prep[k]=(bg,card,cy); return _prep[k]
_xr=np.arange(W,dtype=np.float32)
def wipe_mask(pin,pout):
    """revela da esquerda p/ direita (entrada) e esconde da esquerda p/ direita (saída); borda suave"""
    edge=70.0
    xin=pin*(W+2*edge)-edge; m=np.clip((xin-_xr)/edge+0.5,0,1)
    if pout>0:
        xo=pout*(W+2*edge)-edge; m=m*np.clip((_xr-xo)/edge+0.5,0,1)
    return Image.fromarray((np.tile(m,(H,1))*255).astype(np.uint8),"L"),xin,(pout*(W+2*edge)-edge if pout>0 else None)
def apply_wipe(lay,pin,pout):
    if pin>=1 and pout<=0: return lay
    m,xin,xo=wipe_mask(pin,pout)
    a=Image.fromarray((np.asarray(lay.getchannel("A")).astype(np.float32)*np.asarray(m)/255).astype(np.uint8),"L"); lay.putalpha(a)
    d=ImageDraw.Draw(lay)
    for x in ([xin] if pin<1 else [])+([xo] if (xo is not None and pout<1) else []):
        if 0<x<W: d.line((x,0,x,H),fill=CH+(200,),width=3)
    return lay
class ImgCard:
    """imagem inteira sobre fundo desfocado dela mesma; entra suave, empurra devagar (sem cortar)"""
    def __init__(s,name,t0,t1,label=None,sub=None,fi=0.45,fo=0.4,maxh=1180,cy=820,base_alpha=1.0,rise=True):
        s.name=name; s.t0=t0; s.t1=t1; s.label=label; s.sub=sub; s.fi=fi; s.fo=fo; s.maxh=maxh; s.cy=cy; s.ba=base_alpha; s.rise=rise
    def draw(s,cv,t):
        if not (s.t0<=t<s.t1): return
        a=ease((t-s.t0)/s.fi)*(1-ease((t-(s.t1-s.fo))/s.fo)) if s.fo>0 else ease((t-s.t0)/s.fi)
        bg,card,cy=prep(s.name,maxh=s.maxh,cy=s.cy)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); lay.alpha_composite(bg)
        u=(t-s.t0)/max(0.1,s.t1-s.t0); sc=(1/1.045)*(1.0+0.04*u)
        cw,chh=int(card.width*sc),int(card.height*sc); c=card.resize((cw,chh),Image.BILINEAR)
        dy=int((1-ease((t-s.t0)/0.6))*28) if s.rise else 0
        x=(W-cw)//2; y=s.cy-chh//2+dy
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x+6,y+18,x+cw+6,y+chh+18),18,fill=(0,0,0,160)); lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
        lay.alpha_composite(c,(x,y))
        d=ImageDraw.Draw(lay)
        if s.label:
            la=ease((t-s.t0-0.35)/0.4)
            ly=y+chh+62; gold_line(d,540,ly-30,120,ease((t-s.t0-0.3)/0.5),la)
            spaced(d,(540,ly),s.label,F("med",30),IVORY,la,0.32)
            if s.sub: d.text((540,ly+48),s.sub,font=F("serif_i",34),fill=CH+(int(255*la),),anchor="mm")
        pin=ease((t-s.t0)/s.fi); pout=ease((t-(s.t1-s.fo))/s.fo) if s.fo>0 else 0
        lay=apply_wipe(lay,pin,pout)
        cv.alpha_composite(lay)
class Dark:
    def __init__(s,t0,t1,fi=0.35,fo=0.35,fn=None): s.t0=t0; s.t1=t1; s.fi=fi; s.fo=fo; s.fn=fn
    def draw(s,cv,t):
        if not (s.t0<=t<s.t1): return
        a=(ease((t-s.t0)/s.fi) if s.fi>0 else 1)*(1-ease((t-(s.t1-s.fo))/s.fo) if s.fo>0 else 1)
        lay=Image.new("RGBA",(W,H),(9,9,11,255))
        g=Image.new("L",(W,H),0); ImageDraw.Draw(g).ellipse((-300,300,W+300,1500),fill=40); g=g.filter(ImageFilter.GaussianBlur(160))
        lay.alpha_composite(Image.merge("RGBA",(Image.new("L",(W,H),60),Image.new("L",(W,H),50),Image.new("L",(W,H),38),g)))
        if s.fn: s.fn(lay,t)
        pin=ease((t-s.t0)/s.fi) if s.fi>0 else 1; pout=ease((t-(s.t1-s.fo))/s.fo) if s.fo>0 else 0
        lay=apply_wipe(lay,pin,pout)
        cv.alpha_composite(lay)
els=[]
# ===== PARTE A (selfie na rua) =====
# título de abertura discreto
def abre(cv,t):
    a=ease((t-2.6)/0.5)*(1-ease((t-6.25)/0.3)); d=ImageDraw.Draw(cv)
    if a<=0: return
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lay).rectangle((0,180,W,560),fill=(0,0,0,int(90*a))); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(60)))
    gold_line(d,540,250,160,ease((t-2.6)/0.6),a)
    spaced(d,(540,300),"O MELHOR 4 QUARTOS",F("med",34),WHITE,a,0.3)
    shadow_text(cv,(540,372),"da Savassi",F("serif_i",64),CH,a)
    shadow_text(cv,(540,462),"não está na Savassi.",F("serif_i",56),IVORY,ease((t-4.8)/0.5)*a)
els.append(Func(abre,2.6,6.55))
# contraste: a "bagunça" da Savassi (foto CC BY 3.0, Andrevruas / Wikimedia Commons)
def credit(cv,txt,a):
    if a>0: ImageDraw.Draw(cv).text((540,1880),txt,font=F("med",20),fill=(200,200,200,int(170*a)),anchor="mm")
def endereco(cv,t):
    a=ease((t-6.6)/0.5)*(1-ease((t-9.6)/0.35)); d=ImageDraw.Draw(cv)
    gold_line(d,540,232,140,ease((t-6.6)/0.6),a)
    spaced(d,(540,280),"RUA MARANHÃO, 1.150",F("med",32),WHITE,a,0.28)
    shadow_text(cv,(540,350),"Funcionários",F("serif_i",62),CH,a)
els.append(Func(endereco,6.6,9.95))
def escute(cv,t):
    a=ease((t-oA(10.3))/0.5)*(1-ease((t-12.4)/0.35))
    shadow_text(cv,(540,820),"escute.",F("serif_i",86),IVORY,a,sa=180)
els.append(Func(escute,oA(10.3),12.75))
# vida a pé
LIST=[("Pátio Savassi",23.54),("Colégio Arnaldo · Santo Antônio",24.64),("Bodytech · Smart Fit",25.66),("Farmácias",26.36),("Padarias · Verdemar",27.04)]
els.append(ImgCard("bairro_afonso",oA(20.6),oA(24.4),fi=0.4,fo=0.35,maxh=760,cy=640,rise=True))
els.append(ImgCard("bairro_arnaldo",oA(24.2),oA(28.7),fi=0.35,fo=0.35,maxh=760,cy=640,rise=False))
def ape(cv,t):
    a0=ease((t-oA(20.9))/0.4)*(1-ease((t-oA(28.6))/0.3)); d=ImageDraw.Draw(cv)
    if a0<=0: return
    gold_line(d,540,1065,120,ease((t-oA(20.9))/0.5),a0)
    spaced(d,(540,1110),"TUDO A PÉ",F("med",34),WHITE,a0,0.35)
    for k,(s_,ts) in enumerate(LIST):
        a=ease((t-oA(ts)+0.1)/0.35)*a0
        if a<=0: continue
        y=1185+k*62; dx=int((1-ease((t-oA(ts)+0.1)/0.4))*24)
        d.ellipse((540-200+dx-5,y-5,540-200+dx+5,y+5),fill=CH+(int(255*a),))
        d.text((540-180+dx,y),s_,font=F("serif",40),fill=IVORY+(int(255*a),),anchor="lm")
els.append(Func(ape,oA(20.9),oA(28.75)))
els.append(ImgCard("entrada",oA(28.6),oA(31.2),label="ESPLANADA VERDE NA ENTRADA",fi=0.4,fo=0.3,maxh=900))
els.append(ImgCard("hall",oA(31.0),BSTART+0.6,label="HALL DE ENTRADA",fi=0.35,fo=0.35,maxh=900))
# ===== PARTE B =====
def bairro_txt(cv,t):
    a=ease((t-oB(0.3))/0.5)*(1-ease((t-oB(4.0))/0.3)); d=ImageDraw.Draw(cv)
    if a<=0: return
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lay).rectangle((0,1240,W,1520),fill=(0,0,0,int(120*a))); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(50)))
    gold_line(d,540,1290,140,ease((t-oB(0.3))/0.6),a)
    spaced(d,(540,1340),"SAVASSI · FUNCIONÁRIOS",F("med",32),WHITE,a,0.32)
    shadow_text(cv,(540,1415),"um dos m² mais valorizados de BH",F("serif_i",52),CH,ease((t-oB(1.2))/0.5)*a)
els.append(Func(bairro_txt,oB(0.3),oB(4.1)))
def astro_title(cv,t):
    t0=oB(5.5); a=ease((t-t0)/0.7)*(1-ease((t-oB(9.2))/0.35)); d=ImageDraw.Draw(cv)
    if a<=0: return
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    dl.rectangle((0,560,W,1000),fill=(0,0,0,int(110*a)))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(60)))
    n=int(5*ease((t-t0)/1.0)+0.999)
    spaced(d,(540,760),"ASTRO"[:max(0,n)].ljust(5," "),F("serif",150),IVORY,a,0.42)
    gold_line(d,540,860,300,ease((t-t0-0.4)/0.8),a)
    spaced(d,(540,905),"RESIDENCIAL · EPO",F("med",28),CH,ease((t-t0-0.6)/0.5)*a,0.4)
els.append(Func(astro_title,oB(5.5),oB(9.3)))
els.append(ImgCard("fach_maranhao",oB(9.25),oB(14.6),fi=0.45,fo=0.4,maxh=1150))
def epo(cv,t):
    a=ease((t-oB(9.9))/0.5)*(1-ease((t-oB(14.4))/0.3)); d=ImageDraw.Draw(cv)
    if a<=0: return
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lay).rounded_rectangle((90,1290,990,1520),26,fill=(8,8,10,int(200*a)),outline=CH+(int(160*a),),width=2); cv.alpha_composite(lay)
    shadow_text(cv,(540,1360),"+400 empreendimentos",F("serif",62),IVORY,a,blur=6)
    spaced(d,(540,1450),"ENTREGUES PELA EPO · DESDE 1992",F("med",26),CH,ease((t-oB(11.6))/0.4)*a,0.3)
els.append(Func(epo,oB(9.9),oB(14.62)))
# acabamento e lazer
els.append(ImgCard("sala4a",oB(20.0)-0.05,oB(21.65),label="SALA · 4 QUARTOS",fi=0.35,fo=0.25,maxh=900))
els.append(ImgCard("piscina",oB(21.55),oB(22.95),label="PISCINA",fi=0.25,fo=0.25,maxh=900,rise=False))
els.append(ImgCard("gourmet",oB(22.85),oB(23.95),label="GOURMET",fi=0.25,fo=0.25,maxh=900,rise=False))
els.append(ImgCard("fitness",oB(23.85),oB(25.05),label="FITNESS",fi=0.25,fo=0.3,maxh=900,rise=False))
# 62 -> 17
def grid(lay,t):
    d=ImageDraw.Draw(lay); t0=oB(28.4)
    spaced(d,(540,430),"UM PRÉDIO DE POUCAS UNIDADES",F("med",30),GREY,ease((t-t0)/0.4),0.3)
    cols,rows=8,8; sz=74; gap=16; x0=540-(cols*sz+(cols-1)*gap)/2; y0=560
    sold_t=oB(31.6); rem=set([2,5,9,14,17,22,26,31,35,38,43,46,50,53,57,59,61])
    for k in range(62):
        r,c=divmod(k,cols); x=x0+c*(sz+gap); y=y0+r*(sz+gap)
        ap=ease((t-t0-k*0.012)/0.25)
        if ap<=0: continue
        if k in rem: col=CH; al=1.0
        else:
            f=ease((t-sold_t-(k%9)*0.03)/0.5); col=tuple(int(CH[i]*(1-f)+60*f) for i in range(3)); al=1-0.45*f
        d.rounded_rectangle((x,y,x+sz,y+sz),10,fill=col+(int(255*ap*al),))
        if k in rem and t>=sold_t+0.6:
            g=0.5+0.5*math.sin((t-sold_t)*5+k)
            d.rounded_rectangle((x-3,y-3,x+sz+3,y+sz+3),12,outline=CH+(int(120*g),),width=2)
    if t<oB(32.3):
        n=int(62*ease((t-oB(29.9))/0.6));
        if n>0: lay.alpha_composite(Image.new("RGBA",(W,H),(0,0,0,0)))
        shadow_text(lay,(540,1400),f"{n} unidades" if n>0 else "",F("serif",86),IVORY,ease((t-oB(29.9))/0.3),blur=6)
    else:
        a=ease((t-oB(32.3))/0.4); n=int(62-45*ease((t-oB(32.3))/0.7))
        spaced(d,(540,1360),"RESTAM APENAS",F("med",34),CH,a,0.35)
        shadow_text(lay,(540,1470),f"{n}",F("serif",170),IVORY,a,blur=8)
els.append(Dark(oB(28.3),oB(33.70),fi=0.4,fo=0.35,fn=grid))
# especificações + garden/coberturas
def specs(cv,t):
    a=ease((t-oB(36.4))/0.5)*(1-ease((t-oB(39.9))/0.3)); d=ImageDraw.Draw(cv)
    if a<=0: return
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lay).rounded_rectangle((80,1150,1000,1510),28,fill=(8,8,10,int(205*a)),outline=CH+(int(150*a),),width=2); cv.alpha_composite(lay)
    shadow_text(cv,(540,1225),"4 quartos · 150 e 163 m²",F("serif",58),IVORY,a,blur=6)
    gold_line(d,540,1280,160,a,a)
    spaced(d,(540,1335),"2 SUÍTES + 2 SEMISSUÍTES",F("med",30),CH,ease((t-oB(37.0))/0.4)*a,0.25)
    spaced(d,(540,1395),"3 VAGAS · ELEVADORES EXCLUSIVOS",F("med",30),CH,ease((t-oB(37.6))/0.4)*a,0.25)
els.append(ImgCard("sala_amp",oB(33.7),oB(40.0),fi=0.4,fo=0.35,maxh=820,cy=740))
els.append(Func(specs,oB(36.4),oB(40.0)))
els.append(ImgCard("cob_terraco",oB(39.9),oB(43.48)+0.02,label="GARDENS E COBERTURAS",sub="gardens de até 418 m²",fi=0.4,fo=0.3,maxh=900))
# final: restam 17 sobre o prédio real
def fim_txt(cv,t):
    a=ease((t-oB(47.3))/0.6)*(1-ease((t-(END-0.25))/0.25)); d=ImageDraw.Draw(cv)
    if a<=0: return
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lay).rectangle((0,1260,W,1560),fill=(0,0,0,int(120*a))); cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(50)))
    gold_line(d,540,1300,140,ease((t-oB(47.3))/0.6),a)
    spaced(d,(540,1350),"ASTRO · FUNCIONÁRIOS",F("med",32),WHITE,a,0.32)
    shadow_text(cv,(540,1430),"restam 17 unidades",F("serif_i",68),CH,ease((t-oB(48.0))/0.5)*a)
els.append(Func(fim_txt,oB(47.3),END))
# cartela final
def endcard(lay,t):
    u=t-END; d=ImageDraw.Draw(lay)
    spaced(d,(540,720),"ASTRO",F("serif",140),IVORY,ease(u/0.6),0.42)
    gold_line(d,540,815,280,ease((u-0.2)/0.7),ease(u/0.6))
    spaced(d,(540,862),"RESIDENCIAL · EPO",F("med",28),CH,ease((u-0.3)/0.5),0.4)
    d.text((540,985),"Rua Maranhão, 1.150 · Funcionários",font=F("serif",44),fill=IVORY+(int(255*ease((u-0.5)/0.5)),),anchor="mm")
    d.text((540,1050),"4 quartos · gardens · coberturas",font=F("serif_i",40),fill=CH+(int(255*ease((u-0.7)/0.5)),),anchor="mm")
    a=ease((u-1.0)/0.5)
    if a>0:
        d.rounded_rectangle((300,1150,780,1250),50,outline=CH+(int(255*a),),width=3)
        spaced(d,(540,1200),"AGENDE SUA VISITA",F("med",30),IVORY,a,0.25)
        d.text((540,1300),"fale comigo no direct",font=F("serif_i",36),fill=(220,214,204,int(255*a)),anchor="mm")
    d.text((540,1840),"Imagens ilustrativas. Consulte memorial descritivo e condições.",font=F("med",22),fill=(160,156,150,int(200*ease((u-1.0)/0.5))),anchor="mm")
els.append(Dark(END,T,fi=0.45,fo=0,fn=endcard))
# encadeia cartões seguidos: o de baixo só sai depois que o de cima entrou por completo (sem "piscar" o fundo)
cards=[e for e in els if isinstance(e,ImgCard)]
for a_,b_ in zip(cards,cards[1:]):
    if b_.t0<=a_.t1+0.05 and b_.t0>a_.t0:
        a_.t1=b_.t0+b_.fi+0.04; a_.fo=0.0
if os.environ.get("PREVIEW"):
    fr0=None
    for t in [float(x) for x in os.environ["PREVIEW"].split(",")]:
        cv=Image.new("RGBA",(W,H),(70,80,90,255))
        for e in els:
            if getattr(e,"t0",0)<=t<getattr(e,"t1",T): e.draw(cv,t)
        cv.convert("RGB").resize((270,480)).save(f"{B}/pv_{t:06.2f}.png")
    sys.exit()
ov=f"{B}/overlay.mov"
if not os.path.exists(ov): render_overlay(els,T,ov)
# ---------- legendas (frases, discretas) ----------
FIXW={}
st=["Style: Cap,Inter SemiBold,52,&H00F3EDE4,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,0.5,0,1,2.2,1.5,2,90,90,250,1"]
ev=word_captions(WA,"Cap","&H84B8D6&",oA(33.1),maxw=4,maxc=24,upper=False,phrase=True)+word_captions(WB,"Cap","&H84B8D6&",END,maxw=4,maxc=24,upper=False,phrase=True)
assf=f"{B}/c.ass"; open(assf,"w").write(ass_head(st)+"\n".join(ev)+"\n")
# ---------- base (planos reais) ----------
SHOTS=[("9664",0.0,0.0,12.75),("9664",12.75,13.95,19.15),("9668",31.90,0.0,15.01),("9668",46.91,20.00,4.94),("9673",51.85,0.6,3.35),
       ("9668",55.20,28.30,5.40),("9674",60.60,2.2,3.40),("9668",64.00,37.10,6.39),("9668",70.39,46.22,7.27)]
base=f"{B}/base.mkv"
if not os.path.exists(base):
    ins=[];fg=[];labs=[]
    cur=0.0; segs=[]
    for k,(n,o0,s0,d) in enumerate(SHOTS):
        if o0>cur+1e-3: segs.append(("black",cur,o0-cur))
        segs.append((n,s0,d)); cur=o0+d
    segs.append(("black",cur,T-cur))
    GR="eq=contrast=1.07:saturation=0.9:gamma=0.97,colorbalance=rs=-0.02:bs=0.03:rh=0.04:bh=-0.03,vignette=PI/5"
    for k,sg in enumerate(segs):
        if sg[0]=="black":
            nf=round(sg[2]*FPS); fg.append(f"color=c=0x09090b:s=1080x1920:r={FPS},trim=end_frame={nf},setpts=PTS-STARTPTS,format=yuv420p[v{k}]")
        else:
            n,s0,d=sg; nf=round(d*FPS); ins+=["-ss",f"{s0:.3f}","-t",f"{d+0.5:.3f}","-i",f"{RAW}/IMG_{n}.MOV"]; i=len(ins)//6-1
            z=1.06 if n=="9664" else 1.10
            fg.append(f"[{i}:v]fps={FPS},trim=end_frame={nf},setpts=PTS-STARTPTS,scale={int(1080*z)//2*2}:{int(1920*z)//2*2}:flags=lanczos,crop=1080:1920,{GR},format=yuv420p[v{k}]")
        labs.append(f"[v{k}]")
    fg.append("".join(labs)+f"concat=n={len(segs)}:v=1:a=0[v]")
    run(ins+["-filter_complex",";".join(fg),"-map","[v]","-c:v","libx264","-crf","16","-preset","fast",base])
# ---------- áudio ----------
VC="highpass=f=90,afftdn=nr=7:nf=-42:tn=1,equalizer=f=250:t=q:w=1.0:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=2,equalizer=f=7000:t=q:w=1.0:g=1,deesser=i=0.2,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000"
def take(n,segs):
    p=[];l=[]
    for k,(a,b) in enumerate(segs):
        p.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.03:.3f}:d=0.03[s{k}]"); l.append(f"[s{k}]")
    out=f"{B}/voz_{n}.wav"
    run(["-i",f"{RAW}/IMG_{n}.MOV","-filter_complex",";".join(p)+";"+"".join(l)+f"concat=n={len(segs)}:v=0:a=1,{VC}[o]","-map","[o]","-ac","1",out]); return out
va=take("9664",SEGA); vb=take("9668",SEGB)
mus=f"{B}/music.wav"
subprocess.run(["python3","-I",f"{A}/music_lux.py",mus,f"{T:.3f}",f"{oB(24.98):.3f}",f"{oB(28.4):.3f}",f"{END:.3f}"],check=True)
fgc=[f"[0:v]format=yuv420p[bv]",f"[1:v]format=yuva420p[ov]",
     f"[bv][ov]overlay=0:0:eof_action=pass,ass={assf}:fontsdir=/usr/share/fonts,fade=t=in:d=0.4,format=yuv420p[vo]",
     f"[2:a]apad[va]",f"[3:a]adelay={int(BSTART*1000)},apad[vb]",
     "[va][vb]amix=inputs=2:normalize=0:duration=longest,aformat=channel_layouts=stereo,asplit[vz][key]",
     f"[4:a]volume=0.22,aformat=channel_layouts=stereo[mu]",
     "[mu][key]sidechaincompress=threshold=0.035:ratio=4:attack=30:release=600[md]",
     f"[vz][md]amix=inputs=2:duration=longest:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T-1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.89[ao]"]
run(["-i",base,"-i",ov,"-i",va,"-i",vb,"-i",mus,"-filter_complex",";".join(fgc),"-map","[vo]","-map","[ao]","-t",f"{T:.3f}",
     "-c:v","libx264","-preset","medium","-crf","18","-maxrate","10M","-bufsize","20M","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{B}/final.mp4"])
light(f"{B}/final.mp4",f"{B}/final_leve.mp4")
print("ok",round(END,2),round(T,2))
