import json, html
from content import SECTIONS, INTRO_SEC
WPS=2.3
def mmss(t): return f"{int(t//60)}:{int(t%60):02d}"
t=0; md=["# VERA-8 kompakt – Sprechskript\n",
"Stand: 30.11.2026. Fakten aus der Vorgabe, abgeglichen mit qua-lis.nrw.de (VERA-Übersicht und Seite „Unterstützung für die aktuelle VERA-Durchführung“). Testdauer der Fremdsprache: Stand 2026 (für 2027 keine Angabe gefunden).\n",
f"Gesamt: {sum(len(s['text'].split()) for s in SECTIONS)} Wörter, ca. 4 Minuten inkl. Intro.\n",
f"## 0:00 – {mmss(INTRO_SEC)} Intro (ohne Sprecher)\n\n**Bild:** Animiertes Logo „VERA-8 kompakt“, einfliegende Linien, Sound-Stinger.\n"]
t=INTRO_SEC
for i,s in enumerate(SECTIONS,1):
    d=len(s['text'].split())/WPS+1
    md.append(f"## {mmss(t)} – {mmss(t+d)} | {i}. {s['title']}\n\n**Bild:** {s['visual']}  \n**Layout:** {'Sprecher rechts groß, links Grafik' if s['mode']=='right' else 'Vollbild-Grafik, Sprecher im kleinen Fenster unten rechts'}\n\n{s['text']}\n")
    t+=d
md.append(f"## {mmss(t)} – {mmss(t+4)} Abspann\n\n**Bild:** Logo „VERA-8 kompakt“, Hinweis auf Beispielaufgaben iqb.hu-berlin.de/vera/aufgaben.\n")
open('../skript.md','w').write("\n".join(md))
data=json.dumps([{"t":s["title"],"x":s["text"]} for s in SECTIONS],ensure_ascii=False)
tpl=open('teleprompter_tpl.html').read().replace("/*DATA*/[]",data)
open('../teleprompter.html','w').write(tpl)
print(mmss(t+4))
