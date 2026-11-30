import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080; FPS=30
FB="/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FR="/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
_fc={}
def F(sz,b=True):
    k=(sz,b)
    if k not in _fc: _fc[k]=ImageFont.truetype(FB if b else FR,sz)
    return _fc[k]
NAVY=(10,22,40); NAVY2=(22,44,74); AMBER=(255,176,0); TEAL=(62,193,211); WHITE=(245,247,250); CARD=(255,255,255); INK=(18,28,45); GREY=(120,132,150)
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def eio(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def prog(t,t0,d=0.6): return eo((t-t0)/d)

def wrap(txt,font,maxw):
    words=txt.split(); lines=[]; cur=""
    for w in words:
        test=(cur+" "+w).strip()
        if font.getlength(test)<=maxw: cur=test
        else:
            if cur: lines.append(cur)
            cur=w
    if cur: lines.append(cur)
    return lines

def rr(d,box,r,fill,outline=None,width=0): d.rounded_rectangle(box,r,fill=fill,outline=outline,width=width)

def shadowed(img,rad=18,off=8,alpha=110):
    w,h=img.size; pad=rad*3
    out=Image.new("RGBA",(w+pad*2,h+pad*2),(0,0,0,0))
    a=img.split()[3].point(lambda v: v*alpha//255)
    sh=Image.new("RGBA",img.size,(0,0,0,255)); sh.putalpha(a)
    out.alpha_composite(sh,(pad,pad+off)); out=out.filter(ImageFilter.GaussianBlur(rad))
    out.alpha_composite(img,(pad,pad)); return out,pad

def card(w,title,sub=None,accent=AMBER,icon=None,tsz=44,ssz=30,dark=False,h=None):
    tf,sf=F(tsz),F(ssz,False)
    x0=36+(90 if icon else 0); tw=w-x0-30
    tl=wrap(title,tf,tw); sl=wrap(sub,sf,tw) if sub else []
    hh=28+len(tl)*int(tsz*1.18)+(10+len(sl)*int(ssz*1.3) if sl else 0)+26
    if icon: hh=max(hh,120)
    if h: hh=max(hh,h)
    img=Image.new("RGBA",(w,hh),(0,0,0,0)); d=ImageDraw.Draw(img)
    bg=(20,36,62,240) if dark else CARD+(250,)
    rr(d,(0,0,w-1,hh-1),18,bg); d.rounded_rectangle((0,0,12,hh-1),6,fill=accent)
    if icon: icon(d,36+38,hh//2,38,accent)
    y=28; col=WHITE if dark else INK
    for l in tl: d.text((x0,y),l,font=tf,fill=col); y+=int(tsz*1.18)
    if sl:
        y+=10
        for l in sl: d.text((x0,y),l,font=sf,fill=(200,210,225) if dark else (70,82,100)); y+=int(ssz*1.3)
    return shadowed(img)

def chip(txt,sz=30,fill=AMBER,col=INK):
    f=F(sz); w=int(f.getlength(txt))+44; h=int(sz*1.7)
    img=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    rr(d,(0,0,w-1,h-1),h//2,fill+(255,)); d.text((22,(h-sz)//2-2),txt,font=f,fill=col)
    return shadowed(img,10,4,90)

def paste_anim(frame,item,x,y,p,mode="left",dist=120):
    img,pad=item
    if p<=0: return
    if mode=="left": dx,dy=-(1-p)*dist,0
    elif mode=="up": dx,dy=0,(1-p)*dist*0.6
    else: dx,dy=0,0
    if p<1:
        a=np.array(img); a[...,3]=(a[...,3]*p).astype(np.uint8); im=Image.fromarray(a)
        if mode=="pop":
            s=0.85+0.15*p; nw,nh=int(img.width*s),int(img.height*s)
            im=im.resize((nw,nh),Image.BILINEAR); dx=(img.width-nw)/2; dy=(img.height-nh)/2
    else: im=img
    frame.alpha_composite(im,(int(x-pad+dx),int(y-pad+dy)))

# ---------- icons (draw at center cx,cy radius r) ----------
def ic_book(d,cx,cy,r,c):
    d.polygon([(cx-r,cy-r*.7),(cx,cy-r*.55),(cx,cy+r*.8),(cx-r,cy+r*.65)],fill=c)
    d.polygon([(cx+r,cy-r*.7),(cx,cy-r*.55),(cx,cy+r*.8),(cx+r,cy+r*.65)],fill=tuple(int(v*.8) for v in c))
def ic_math(d,cx,cy,r,c):
    rr(d,(cx-r,cy-r,cx+r,cy+r),12,c); f=F(int(r*.8))
    for (s,ox,oy) in (("+",-.5,-.5),("−",.5,-.5),("×",-.5,.5),("÷",.5,.5)):
        tw=f.getlength(s); d.text((cx+ox*r-tw/2,cy+oy*r-r*.45),s,font=f,fill=INK)
def ic_bubble(d,cx,cy,r,c):
    d.ellipse((cx-r,cy-r*.8,cx+r,cy+r*.6),fill=c); d.polygon([(cx-r*.4,cy+r*.4),(cx-r*.7,cy+r),(cx,cy+r*.5)],fill=c)
    f=F(int(r*.55)); t="EN FR"; d.text((cx-f.getlength(t)/2,cy-r*.42),t,font=f,fill=INK)
def ic_cal(d,cx,cy,r,c):
    rr(d,(cx-r,cy-r*.8,cx+r,cy+r),10,WHITE); d.rectangle((cx-r,cy-r*.8,cx+r,cy-r*.3),fill=c)
    for i in range(3):
        for j in range(3): d.rectangle((cx-r*.7+i*r*.5,cy-r*.1+j*r*.35,cx-r*.45+i*r*.5,cy+r*.1+j*r*.35),fill=GREY)
def ic_screen(d,cx,cy,r,c):
    rr(d,(cx-r,cy-r*.75,cx+r,cy+r*.45),8,c); d.rectangle((cx-r*.85,cy-r*.6,cx+r*.85,cy+r*.3),fill=(30,50,80))
    d.rectangle((cx-r*.15,cy+r*.45,cx+r*.15,cy+r*.75),fill=c); d.rectangle((cx-r*.5,cy+r*.75,cx+r*.5,cy+r*.85),fill=c)
def ic_paper(d,cx,cy,r,c):
    d.polygon([(cx-r*.7,cy-r),(cx+r*.4,cy-r),(cx+r*.7,cy-r*.7),(cx+r*.7,cy+r),(cx-r*.7,cy+r)],fill=WHITE)
    for i in range(5): d.line((cx-r*.45,cy-r*.5+i*r*.3,cx+r*.45,cy-r*.5+i*r*.3),fill=c,width=4)
def ic_ear(d,cx,cy,r,c):
    d.arc((cx-r*.7,cy-r,cx+r*.7,cy+r*.4),150,30,fill=c,width=10); d.line((cx+r*.6,cy-r*.15,cx,cy+r*.9),fill=c,width=10)
def ic_eye(d,cx,cy,r,c):
    d.ellipse((cx-r,cy-r*.55,cx+r,cy+r*.55),outline=c,width=8); d.ellipse((cx-r*.35,cy-r*.35,cx+r*.35,cy+r*.35),fill=c)
def ic_check(d,cx,cy,r,c):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c); d.line((cx-r*.45,cy,cx-r*.1,cy+r*.4,cx+r*.5,cy-r*.4),fill=INK,width=10)
def ic_chart(d,cx,cy,r,c):
    for i,hh in enumerate((.5,.9,.7,1.3)): d.rectangle((cx-r+i*r*.5,cy+r-hh*r*1.4+.3*r,cx-r+i*r*.5+r*.35,cy+r),fill=c)
def ic_people(d,cx,cy,r,c):
    for ox in (-.45,.45):
        d.ellipse((cx+ox*r-r*.25,cy-r*.8,cx+ox*r+r*.25,cy-r*.3),fill=c); d.pieslice((cx+ox*r-r*.45,cy-r*.15,cx+ox*r+r*.45,cy+r*1.1),180,360,fill=c)
def ic_doc(d,cx,cy,r,c): ic_paper(d,cx,cy,r,c)
def ic_bulb(d,cx,cy,r,c):
    d.ellipse((cx-r*.7,cy-r,cx+r*.7,cy+r*.4),fill=c); d.rectangle((cx-r*.3,cy+r*.3,cx+r*.3,cy+r*.8),fill=GREY)
def ic_web(d,cx,cy,r,c):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=c,width=7); d.ellipse((cx-r*.45,cy-r,cx+r*.45,cy+r),outline=c,width=5)
    d.line((cx-r,cy,cx+r,cy),fill=c,width=5)
