from gfx import *
import scenes
def bgdark(t):
    return scenes.bg_frame("grid",t,10)
LINES=[(180,AMBER,1,0.0),(300,TEAL,-1,0.1),(760,AMBER,-1,0.2),(880,TEAL,1,0.05),(430,WHITE,1,0.25),(650,WHITE,-1,0.3)]
def intro(t):
    fr=bgdark(t); d=ImageDraw.Draw(fr)
    for y,c,dirn,dl in LINES:
        p=eo((t-dl)/0.9); q=eo((t-3.2-dl)/1.0)
        L=1500
        if dirn>0: xa=-L+(W)*p; xb=xa+L*(1-q*0.0)
        else: xb=W+L-(W)*p; xa=xb-L
        a=int(255*(1-q))
        if a>0: d.line((xa,y,xb,y),fill=c+(a,),width=6 if c!=WHITE else 2)
    # logo box
    p=eo((t-0.8)/0.8); 
    if p>0:
        bw=int(1100*p); x0=W//2-bw//2
        rr(d,(x0,400,x0+bw,620),24,AMBER)
        if p>0.7:
            s=eo((t-1.3)/0.6); f=F(int(150*(0.6+0.4*s))); tx="VERA-8"; tw=f.getlength(tx)
            d.text((W/2-tw/2,510-f.size*0.55),tx,font=f,fill=INK+(int(255*s),))
    p2=eo((t-1.8)/0.7)
    if p2>0:
        f=F(70); tx="kompakt"; tw=f.getlength(tx); x=W/2-tw/2+(1-p2)*300
        d.text((x,650),tx,font=f,fill=WHITE+(int(255*p2),))
    p3=eo((t-2.6)/0.8)
    if p3>0:
        f=F(38,False); tx="Die Vergleichsarbeit in Klasse 8 · Gymnasium NRW · 2027"; tw=f.getlength(tx)
        d.text((W/2-tw/2,760+(1-p3)*30),tx,font=f,fill=(200,212,230,int(255*p3)))
    # light sweep over box
    sw=(t-2.0)/0.9
    if 0<sw<1:
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov); x=W//2-650+1300*sw
        od.polygon([(x,400),(x+80,400),(x+20,620),(x-60,620)],fill=(255,255,255,110)); fr.alpha_composite(ov)
    return fr
def outro(t):
    fr=bgdark(t+20); d=ImageDraw.Draw(fr)
    p=eo(t/0.8); bw=int(900*p); x0=W//2-bw//2
    if p>0: rr(d,(x0,330,x0+bw,510),22,AMBER)
    if p>0.8:
        f=F(120); tx="VERA-8"; d.text((W/2-f.getlength(tx)/2,355),tx,font=f,fill=INK)
    p2=eo((t-0.6)/0.7)
    for i,(tx,sz,b) in enumerate((("kompakt",64,True),("Beispielaufgaben: iqb.hu-berlin.de/vera/aufgaben",38,False),("Quelle: qua-lis.nrw.de (Stand November 2026)",30,False))):
        pp=eo((t-0.6-i*0.3)/0.7)
        if pp>0:
            f=F(sz,b); d.text((W/2-f.getlength(tx)/2,550+i*90+(1-pp)*30),tx,font=f,fill=(WHITE if i==0 else (200,212,230))+(int(255*pp),))
    return fr
