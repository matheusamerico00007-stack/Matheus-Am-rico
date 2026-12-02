CH=(214,184,132); IVORY=(243,237,228); WHITE=(255,255,255); INK=(10,10,12); GREY=(180,176,168)
SERIF="/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf"; SERIF_I="/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"; SERIF_B="/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
def F(name,s):
    return {"serif":lambda:ImageFont.truetype(SERIF,s),"serif_i":lambda:ImageFont.truetype(SERIF_I,s),"serif_b":lambda:ImageFont.truetype(SERIF_B,s)}.get(name,lambda:font(name,s))()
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
        if name.startswith("abs:"): p=name[4:]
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
