from gfx import *
import illus
from content import SECTIONS
WPS=2.3
TICKER="VERA-8 kompakt   +++   Testfenster 2027: 17. Februar bis 10. März   +++   Keine Note – Rückmeldung als Kompetenzstufe   +++   Testtag legt die Schule fest   +++   Beispielaufgaben: iqb.hu-berlin.de/vera/aufgaben   +++   "
PIP=(1570,500,1890,990)   # small speaker window
def word_t(sec,phrase,scale):
    txt=SECTIONS_BY[sec]["text"]; i=txt.find(phrase)
    return (len(txt[:i].split())/WPS)*scale if i>=0 else 0
SECTIONS_BY={s["id"]:s for s in SECTIONS}

class Ctx:
    def __init__(s,sid,dur,scale):
        s.sid,s.dur,s.scale=sid,dur,scale; s.items=[]; s.bg=None; s.extra=[]
    def at(s,phrase,offs=0): return max(0.4,word_t(s.sid,phrase,s.scale)+offs)
    def add(s,item,x,y,t0,mode="left",d=0.7): s.items.append((item,x,y,t0,mode,d))

_tick=None
def ticker_strip():
    global _tick
    if _tick is None:
        f=F(30); txt=TICKER*3; w=int(f.getlength(txt))
        im=Image.new("RGBA",(w,70),(0,0,0,0)); ImageDraw.Draw(im).text((0,18),txt,font=f,fill=WHITE)
        _tick=(im,int(f.getlength(TICKER)))
    return _tick

def chrome(fr,t,title,mode,local_t):
    d=ImageDraw.Draw(fr)
    # top-left bug
    rr(d,(50,40,330,92),10,AMBER); d.text((66,50),"VERA-8",font=F(32),fill=INK); d.text((196,54),"kompakt",font=F(28,False),fill=INK)
    # section kicker
    p=prog(local_t,0.15,0.7)
    if p>0:
        f=F(54); tw=int(f.getlength(title))+60; x1=80+int(tw*p)
        d.rectangle((80,130,x1,212),fill=(255,255,255,235)); d.rectangle((80,130,92,212),fill=AMBER)
        if p>0.6: d.text((112,141),title,font=f,fill=INK)
    # ticker
    d.rectangle((0,1010,W,1080),fill=(8,14,26,255)); d.rectangle((0,1010,W,1014),fill=AMBER)
    im,period=ticker_strip(); off=int((t*120)%period)
    fr.alpha_composite(im.crop((off,0,off+W-200,70)),(200,1010))
    d.rectangle((0,1014,180,1080),fill=AMBER); d.text((30,1030),"INFO",font=F(32),fill=INK)
    if mode=="pip":
        rr(d,(PIP[0]-8,PIP[1]-8,PIP[2]+8,PIP[3]+8),20,AMBER)
        a=np.zeros((PIP[3]-PIP[1],PIP[2]-PIP[0],4),np.uint8); g=np.linspace(0,1,a.shape[0])[:,None]
        for i,(c0,c1) in enumerate(zip((40,80,130),(15,30,55))): a[...,i]=c0*(1-g)+c1*g
        a[...,3]=255; m=Image.fromarray(a); mask=Image.new("L",m.size,0); ImageDraw.Draw(mask).rounded_rectangle((0,0,m.width-1,m.height-1),14,fill=255)
        fr.paste(m,(PIP[0],PIP[1]),mask)

_bgcache={}
def bg_frame(kind,t,dur):
    if kind not in _bgcache:
        if kind in ("desk","books","laptop"):
            im=illus.make(kind); a=np.array(im).astype(np.float32)
            # darken + left gradient for readability
            g=np.clip(1.0-np.linspace(0.75,0.15,a.shape[1]),0.2,1)[None,:,None]
            a=a*0.55*(0.35+0.65*(1-g)); _bgcache[kind]=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
        else:
            a=np.zeros((1296,2304,3),np.float32); yy,xx=np.mgrid[0:1296,0:2304]
            for i,(c0,c1) in enumerate(zip(NAVY2,NAVY)): a[...,i]=c0+(c1-c0)*np.clip((xx/2304*0.6+yy/1296*0.6),0,1)
            im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im)
            for k in range(-20,40): d.line((k*90,0,k*90+1296,1296),fill=(30,55,88),width=2)
            _bgcache[kind]=im
    big=_bgcache[kind]; bw,bh=big.size
    z=1.0+0.12*eio(t/max(dur,1)); cw,ch=bw/z/1.2,bh/z/1.2
    if cw*H/W>ch: cw=ch*W/H
    else: ch=cw*H/W
    px=(bw-cw)*(0.3+0.4*eio(t/max(dur,1))); py=(bh-ch)*0.5
    fr=big.resize((W,H),Image.BILINEAR,box=(px,py,px+cw,py+ch)).convert("RGBA")
    # drifting light orbs
    return fr

def build(sid,dur,scale=1.0):
    c=Ctx(sid,dur,scale); S=SECTIONS_BY.get(sid,{}); mode=S.get("mode","right")
    CW=1100 if mode=="right" else 1420
    X=90; Y=260
    if sid=="anmod":
        c.bg="desk"
        c.add(card(CW-200,"VERA-8 kompakt","Die Vergleichsarbeit in Klasse 8 – am Gymnasium in NRW",tsz=64,ssz=34),X,Y,0.8)
        for i,(txt,ph) in enumerate((("Was ist VERA-8?","worum"),("Termin 2027","wann"),("Die Fächer","was in den"),("Ergebnisse & Tipps","was Sie mit"))):
            c.add(chip(f"{i+1}  {txt}",34,WHITE if i%2 else AMBER),X+20,Y+250+i*90,c.at(ph,0.2))
    elif sid=="was":
        c.bg="grid"
        c.add(card(CW,"Landesweite Vergleichsarbeit","Jahrgangsstufe 8 · alle Schulformen in NRW – auch am Gymnasium",icon=ic_people),X,Y,c.at("landesweite"))
        c.add(card(CW,"Kompetenzen nach den Bildungsstandards","Was Schülerinnen und Schüler in einem Fach können sollen",icon=ic_chart,accent=TEAL),X,Y+210,c.at("Geprüft"))
        c.add(card(CW,"Keine Note","Rückmeldung als Kompetenzstufe – keine Klassenarbeit",icon=ic_check,tsz=54),X,Y+420,c.at("keine Note"),"pop")
    elif sid=="termin":
        c.bg="grid"; c.timeline=True
        c.add(card(700,"Testtag","legt jede Schule selbst fest",icon=ic_cal),X,Y+470,c.at("legt jede"))
        c.add(card(640,"Tipp","Zeitraum schon jetzt vormerken",icon=ic_bulb,accent=TEAL),X+760,Y+470,c.at("Merken"))
    elif sid=="deutsch":
        c.bg="books"
        c.add(card(CW,"Lesen – Pflicht","Deutsch 2027",icon=ic_book,tsz=56),X,Y,c.at("Lesen"),"pop")
        c.add(card(CW,"Auf Papier: + Orthographie","Rechtschreibung",icon=ic_paper,accent=TEAL),X,Y+200,c.at("Auf Papier"))
        c.add(card(CW,"Am Computer: + 1 Wahlmodul pro Klasse",None,icon=ic_screen,accent=TEAL),X,Y+380,c.at("Wird am"))
        xx=X+130
        for i,ch in enumerate(("Orthographie","Zuhören","Sprache und Sprachgebrauch untersuchen")):
            it=chip(ch,28,WHITE); c.add(it,xx,Y+530,c.at("Orthographie, Zuhören",0.4+i*0.6),"up"); xx+=it[0].width-2*it[1]+16
    elif sid=="mathe":
        c.bg="grid"
        c.add(card(CW,"Basismodul: alle Leitideen","Mathematik 2027",icon=ic_math,tsz=56),X,Y,0.8,"pop")
        c.add(card(CW,"Auf Papier: + Daten und Zufall",None,icon=ic_paper,accent=TEAL),X,Y+200,c.at("Auf Papier"))
        c.add(card(CW,"Am Computer: + 1 Wahlmodul pro Klasse",None,icon=ic_screen,accent=TEAL),X,Y+350,c.at("Am Computer"))
        xx=X+130
        for i,ch in enumerate(("Daten und Zufall","Messen","Funktionaler Zusammenhang")):
            it=chip(ch,28,WHITE); c.add(it,xx,Y+500,c.at("Daten und Zufall, Messen",0.3+i*0.6),"up"); xx+=it[0].width-2*it[1]+16
    elif sid=="sprache":
        c.bg="grid"; c.counter=(c.at("90 Minuten",-0.5),)
        c.add(card(680,"Leseverstehen",None,icon=ic_eye),X,Y,c.at("Leseverstehen"))
        c.add(card(620,"Hörverstehen",None,icon=ic_ear,accent=TEAL),X+800,Y,c.at("Hörverstehen"))
        c.add(card(620,"Französisch ab Klasse 5","→ Test in Klasse 8",icon=ic_bubble),X+800,Y+190,c.at("Französisch wird"))
        c.add(card(620,"Französisch ab Klasse 7","→ Teilnahme in Klasse 9 freiwillig",icon=ic_bubble,accent=TEAL),X+800,Y+420,c.at("Hat es"))
    elif sid=="computer":
        c.bg="laptop"
        c.add(card(520,"ganz auf Papier",None,icon=ic_paper,h=130),X,Y,c.at("vollständig auf"),"pop")
        c.add(card(520,"ganz am Computer",None,icon=ic_screen,accent=TEAL,h=130),X+580,Y,c.at("vollständig am"),"pop")
        c.add(card(CW,"Die Schule entscheidet","für alle Klassen gemeinsam",icon=ic_people),X,Y+200,c.at("Diese Entscheidung"))
        c.add(card(CW,"Am Computer: mehr Modul-Auswahl","in Deutsch und Mathematik – auf Papier feste Module",icon=ic_check,accent=TEAL),X,Y+400,c.at("Am Computer"))
    elif sid=="ergebnis":
        c.bg="grid"
        steps=[("Sofort nach der Dateneingabe","Lehrkräfte sehen, wie oft jede Aufgabe gelöst wurde","Die Lehrkräfte"),
               ("Nach ca. 6–8 Wochen, meist im Mai","Kompetenzstufen und Landesvergleich","Die Kompetenzstufen"),
               ("Eltern","Rückmeldung von der Schule","Sie als Eltern"),
               ("Schuldatenblatt","Grundlage für Gespräche mit der Schulaufsicht","Die zusammengefassten")]
        for i,(a,b,ph) in enumerate(steps):
            c.add(card(CW,a,b,accent=(AMBER,TEAL)[i%2],tsz=40,ssz=28),X,Y+i*170-20,c.at(ph))
        c.add(chip("Nicht dabei: Schülerinnen und Schüler in der Deutschförderung",26,WHITE),X,Y+660,c.at("Übrigens"),"up")
    elif sid=="tipps":
        c.bg="books"
        c.add(card(CW,"Kurzfristiges Üben bringt wenig","Hinweis des Landesinstituts",icon=ic_bulb,tsz=50),X,Y,c.at("Kurzfristiges"),"pop")
        c.add(card(CW,"Format kennenlernen","mit Beispielaufgaben",icon=ic_check,accent=TEAL),X,Y+210,c.at("Format"))
        c.add(card(CW,"iqb.hu-berlin.de/vera/aufgaben",None,icon=ic_web,tsz=48,dark=True),X,Y+400,c.at("Dafür gibt"),"up")
    elif sid=="ende":
        c.bg="grid"
        for i,(a,b,ph) in enumerate((("Keine Note","Rückmeldung als Kompetenzstufe","Es gibt keine"),("17.02. – 10.03.2027","Testfenster","das Testfenster"),("Meist im Mai","Rückmeldung","die Rückmeldung"),("Fragen?","Schule Ihres Kindes","Bei Fragen"))):
            c.add(card(CW,a,b,accent=(AMBER,TEAL)[i%2],tsz=44),X,Y+i*170-20,c.at(ph))
    return c

def draw_timeline(fr,c,lt):
    d=ImageDraw.Draw(fr); x0,x1,y=140,1460,520
    p=prog(lt,0.5,1.4); d.line((x0,y,x0+(x1-x0)*p,y),fill=(150,170,200),width=8)
    # Feb 1 .. Mar 31 = 59 days
    def dx(day): return x0+(x1-x0)*day/58
    s,e=dx(16),dx(28+9)
    ps=prog(lt,c.at("vom 17"),1.6)
    if ps>0:
        d.rounded_rectangle((s,y-28,s+(e-s)*ps,y+28),28,fill=AMBER)
    for day,lab in ((0,"1. Feb"),(28,"1. März"),(58,"31. März")):
        if p*58>=day: d.line((dx(day),y-20,dx(day),y+20),fill=WHITE,width=4); d.text((dx(day)-40,y+40),lab,font=F(30,False),fill=(200,210,225))
    if ps>0.3:
        for xx,lab,dy in ((s,"17. Februar 2027",-110),(e,"10. März 2027",-110)):
            a=int(255*min(1,(ps-0.3)/0.4)); f=F(42); tw=f.getlength(lab)
            d.text((xx-tw/2,y+dy),lab,font=f,fill=WHITE+(a,)); d.line((xx,y-60,xx,y-30),fill=AMBER,width=5)
    if ps>0.9:
        f=F(36); t="Testfenster VERA-8"; d.text(((s+e)/2-f.getlength(t)/2,y+80),t,font=f,fill=AMBER)

def draw_counter(fr,c,lt):
    t0=c.counter[0]; p=eo((lt-t0)/1.8)
    if lt<t0-0.5: return
    d=ImageDraw.Draw(fr); x,y=90,450
    a=min(1,(lt-t0+0.5)/0.5)
    rr(d,(x,y,x+740,y+470),24,(255,255,255,int(245*a)))
    n=int(round(90*p)); f=F(200); t=str(n); d.text((x+40,y+30),t,font=f,fill=INK)
    d.text((x+40+f.getlength("90")+20,y+130),"Minuten",font=F(56),fill=INK)
    d.text((x+40,y+260),"inkl. ca. 10 Min. Einführung",font=F(32,False),fill=(70,82,100))
    d.text((x+40,y+300),"und Pausen",font=F(32,False),fill=(70,82,100))
    if p>0.5: rr(d,(x+40,y+370,x+300,y+430),30,TEAL); d.text((x+68,y+382),"Stand 2026",font=F(32),fill=INK)
    # progress ring
    d.arc((x+560,y+260,x+700,y+400),-90,-90+360*p,fill=AMBER,width=18)

def render_frame(c,lt,gt):
    fr=bg_frame(c.bg,lt,c.dur)
    S=SECTIONS_BY[c.sid]
    if getattr(c,"timeline",False): draw_timeline(fr,c,lt)
    if hasattr(c,"counter"): draw_counter(fr,c,lt)
    for item,x,y,t0,mode,d in c.items:
        paste_anim(fr,item,x,y,prog(lt,t0,d),mode)
    chrome(fr,gt,S["title"],S["mode"],lt)
    return fr
