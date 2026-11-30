from gfx import *
IW,IH=2300,1294
def base(top=(30,58,95),bot=(14,28,50)):
    a=np.zeros((IH,IW,3),np.float32); t=np.linspace(0,1,IH)[:,None]
    for i in range(3): a[...,i]=top[i]*(1-t)+bot[i]*t
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")
def window(d,x,y,w,h):
    rr(d,(x,y,x+w,y+h),14,(120,170,210)); d.rectangle((x+w//2-6,y,x+w//2+6,y+h),fill=(70,100,140)); d.rectangle((x,y+h//2-6,x+w,y+h//2+6),fill=(70,100,140))
    rr(d,(x,y,x+w,y+h),14,None,(70,100,140),14)
def plant(d,x,y,s=1):
    d.polygon([(x-40*s,y),(x+40*s,y),(x+30*s,y+90*s),(x-30*s,y+90*s)],fill=(200,110,70))
    for a,l in ((-60,150),(-20,190),(25,170),(65,140),(-90,110),(95,115)):
        r=math.radians(a-90); ex=x+math.cos(r)*l*s; ey=y+math.sin(r)*l*s
        d.ellipse((ex-28*s,ey-55*s,ex+28*s,ey+55*s) if abs(a)<40 else (ex-50*s,ey-25*s,ex+50*s,ey+25*s),fill=(60,150,95))
def desk(d,y): d.rectangle((0,y,IW,y+60),fill=(150,100,60)); d.rectangle((0,y+60,IW,IH),fill=(105,70,45))
def laptop(d,x,y,s=1):
    rr(d,(x,y,x+700*s,y+440*s),22,(50,55,65)); d.rectangle((x+28*s,y+28*s,x+672*s,y+412*s),fill=(235,242,250))
    d.rectangle((x+28*s,y+28*s,x+672*s,y+80*s),fill=(40,90,150))
    for i,(hh,c) in enumerate(((180,AMBER),(260,TEAL),(140,AMBER),(300,TEAL))):
        d.rectangle((x+90*s+i*130*s,y+(390-hh)*s,x+170*s+i*130*s,y+390*s),fill=c)
    d.polygon([(x-80*s,y+440*s),(x+780*s,y+440*s),(x+840*s,y+500*s),(x-140*s,y+500*s)],fill=(80,86,98))
def books(d,x,y,s=1):
    cols=[(200,70,70),(60,120,190),(240,180,60),(70,160,120),(150,90,170)]
    yy=y
    for i,c in enumerate(cols):
        w=(420-i*25)*s; h=60*s; ox=(i%2)*20*s
        rr(d,(x+ox,yy-h,x+ox+w,yy),8,c); d.rectangle((x+ox+20*s,yy-h+12*s,x+ox+30*s,yy-12*s),fill=(255,255,255)); yy-=h+4*s
def mug(d,x,y): rr(d,(x,y,x+110,y+140),16,(240,240,240)); d.arc((x+80,y+30,x+150,y+100),-90,90,fill=(240,240,240),width=16)
def paper(d,x,y,rot=0):
    im=Image.new("RGBA",(420,560),(0,0,0,0)); dd=ImageDraw.Draw(im); rr(dd,(0,0,419,559),10,(250,250,245))
    for i in range(12): dd.line((40,70+i*38,380 if i%3 else 260,70+i*38),fill=(160,170,190),width=6)
    return im.rotate(rot,expand=True,resample=Image.BICUBIC)
def make(kind):
    im=base(); d=ImageDraw.Draw(im)
    if kind=="desk":
        window(d,1450,120,620,520); desk(d,900); laptop(d,700,460); mug(d,1650,760); plant(d,350,810,1.2)
        im.alpha_composite(paper(0,0,-12),(1850,640))
    elif kind=="books":
        window(d,200,120,520,480); desk(d,950); books(d,1250,950,1.3); mug(d,900,810); plant(d,1950,860,1.1)
        im.alpha_composite(paper(0,0,8),(500,700))
    elif kind=="laptop":
        desk(d,900); laptop(d,1100,460,1.05); im.alpha_composite(paper(0,0,-6),(380,500)); im.alpha_composite(paper(0,0,5),(560,560))
        d.line((560,720,760,660),fill=(30,30,30),width=14)
        plant(d,2080,810,1)
    return im.convert("RGB")
