#!/usr/bin/env python3
"""Teil 2: Sprecher freistellen, auf Szenen legen, mischen.
usage: final.py SPRECHER.mp4 [--color 0xRRGGBB] [--name "Vorname Nachname"] [--role "Moderation"] [--sim 0.14] [--blend 0.06] [--test]"""
import sys, os, json, subprocess, re, argparse
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,os.path.dirname(__file__))
from content import SECTIONS, INTRO_SEC
from gfx import F, AMBER, INK, WHITE
B=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","build")); SC=os.path.join(B,"scenes")
OUTF=os.path.abspath(os.path.join(B,"..","VERA-8_Nachrichtenvideo.mp4"))
ap=argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--color"); ap.add_argument("--name",default="")
ap.add_argument("--role",default="VERA-8 kompakt"); ap.add_argument("--sim",type=float,default=0.14); ap.add_argument("--blend",type=float,default=0.06)
ap.add_argument("--test",action="store_true"); ap.add_argument("--rerender",action="store_true"); A=ap.parse_args()
def sh(cmd,**k): return subprocess.run(cmd,check=True,capture_output=True,text=True,**k)
def dur(p): return float(sh(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]).stdout)

V=os.path.abspath(A.video)
# 1) audio
sh(["ffmpeg","-y","-loglevel","error","-i",V,"-vn","-ac","1","-ar","48000",f"{B}/voice_raw.wav"])
# 2) key colour from frame corners (auto-oriented by ffmpeg)
sh(["ffmpeg","-y","-loglevel","error","-ss","1","-i",V,"-frames:v","1",f"{B}/probe.png"])
im=np.array(Image.open(f"{B}/probe.png").convert("RGB")); h,w,_=im.shape
pw,ph=max(8,w//10),max(8,h//10)
patches=np.concatenate([im[:ph,:pw].reshape(-1,3),im[:ph,-pw:].reshape(-1,3),im[h//3:h//3+ph,:pw//2].reshape(-1,3),im[h//3:h//3+ph,-pw//2:].reshape(-1,3)])
col=A.color or "0x%02X%02X%02X"%tuple(int(v) for v in np.median(patches,0))
r,g,b=[int(col[2+i*2:4+i*2],16) for i in range(3)]
desp=""
sat=max(r,g,b)-min(r,g,b)
if sat>60 and g>r*1.2 and g>b*1.2: desp=",despill=type=green"
elif sat>60 and b>r*1.2 and b>g*1.1: desp=",despill=type=blue"
portrait=h>w
print("frame",w,h,"key",col,"despill",desp or "none")
# speaker chain: crop to 9:16, key, soften alpha
keyer=f"chromakey={col}:{A.sim}:{A.blend}" if sat>60 else f"colorkey={col}:{max(A.sim,0.16)}:{A.blend}"
print("keyer",keyer)
KEY=(f"crop='min(iw,ih*9/16)':ih,format=rgba,{keyer},format=yuva444p{desp},"
     f"boxblur=luma_radius=0:chroma_radius=0:alpha_radius=2,format=yuva420p")
if A.test:
    sh(["ffmpeg","-y","-loglevel","error","-ss","1","-i",V,"-f","lavfi","-i","color=c=0x1a2c4a:s=1080x1920",
        "-filter_complex",f"[0:v]scale=-2:1920,{KEY}[k];[1:v][k]overlay=(W-w)/2:0,scale=540:-2","-frames:v","1",f"{B}/keytest.png"])
    print("keytest:",f"{B}/keytest.png"); sys.exit()
# 3) speech bounds + section boundaries via silences
D=dur(f"{B}/voice_raw.wav")
err=subprocess.run(["ffmpeg","-i",f"{B}/voice_raw.wav","-af","silencedetect=noise=-38dB:d=0.45","-f","null","-"],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",err)]; se=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",err)]
sil=list(zip(ss,se+[D]*(len(ss)-len(se))))
start=0.0; end=D
if sil and sil[0][0]<0.1: start=max(0,sil[0][1]-0.25); sil=sil[1:]
if sil and sil[-1][1]>=D-0.05: end=min(D,sil[-1][0]+0.4); sil=sil[:-1]
words=[len(s["text"].split()) for s in SECTIONS]; tot=sum(words); speech=end-start
bounds=[]; acc=0; last=start
for i in range(len(SECTIONS)-1):
    acc+=words[i]; exp=start+speech*acc/tot
    cands=[(abs((a+b)/2-exp)-(b-a)*1.5,(a+b)/2) for a,b in sil if last+2<(a+b)/2<end-2 and abs((a+b)/2-exp)<speech*0.08]
    bt=min(cands)[1] if cands else exp
    bounds.append(bt); last=bt
edges=[start]+bounds+[end]; L=[edges[i+1]-edges[i] for i in range(len(SECTIONS))]
print("speech",round(start,2),round(end,2),"sections",[round(x,1) for x in L])
json.dump({s["id"]:L[i] for i,s in enumerate(SECTIONS)},open(f"{B}/exact.json","w"))
if A.rerender:
    subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),"render_all.py"),f"{B}/exact.json"],check=True)
# 4) background timeline with xfade transitions (T s overlap; durations kept exact)
T=0.5; LEAD=0.3  # speech starts LEAD s before intro ends? keep 0
clips=[("intro",INTRO_SEC)]+[(s["id"],L[i]) for i,s in enumerate(SECTIONS)]+[("outro",6.0)]
inputs=[]; fc=[]
for i,(cid,ln) in enumerate(clips):
    p=f"{SC}/{cid}.mp4"; avail=dur(p); need=ln+T
    inputs+=["-i",p]; pad=max(0,need-avail)
    fc.append(f"[{i}:v]trim=0:{min(need,avail):.3f},setpts=PTS-STARTPTS"+(f",tpad=stop_mode=clone:stop_duration={pad+0.1:.3f}" if pad>0 else "")+f",fps=30,format=yuv420p[c{i}]")
trans=["wipeleft","smoothleft","zoomin","wiperight","slideleft","circleopen","smoothup","wipeleft","smoothleft","zoomin","circleclose","fade"]
prev="c0"; off=0
for i in range(1,len(clips)):
    off+=clips[i-1][1]
    fc.append(f"[{prev}][c{i}]xfade=transition={trans[(i-1)%len(trans)]}:duration={T}:offset={off:.3f}[x{i}]"); prev=f"x{i}"
total=off+clips[-1][1]
# 5) speaker overlays
si=len(clips); inputs+=["-ss",f"{start:.3f}","-t",f"{end-start+0.2:.3f}","-i",V]
t0=INTRO_SEC
fc.append(f"[{si}:v]fps=30,{KEY},setpts=PTS-STARTPTS+{t0}/TB,split[s1][s2]")
fc.append("[s1]scale=-2:1000,fade=t=in:st=%.2f:d=0.4:alpha=1,fade=t=out:st=%.2f:d=0.4:alpha=1[big]"%(t0,t0+end-start-0.2))
fc.append("[s2]scale=-2:490[small]")
pip=[]; right=[]
for i,s in enumerate(SECTIONS):
    a,bb=t0+edges[i]-start,t0+edges[i+1]-start
    (pip if s["mode"]=="pip" else right).append(f"between(t,{a+0.25:.2f},{bb+0.25:.2f})")
fc.append(f"[{prev}][big]overlay=x=W-w-70:y=1010-h:eof_action=pass:enable='{'+'.join(right)}'[o1]")
fc.append(f"[o1][small]overlay=x=1730-w/2:y=500:eof_action=pass:enable='{'+'.join(pip) or 0}'[o2]")
last="o2"
# lower third
if A.name:
    lt=Image.new("RGBA",(900,150),(0,0,0,0)); d=ImageDraw.Draw(lt)
    d.rectangle((0,0,16,150),fill=AMBER); d.rectangle((16,0,899,92),fill=(255,255,255,245)); d.rectangle((16,92,640,150),fill=(10,22,40,240))
    d.text((44,16),A.name,font=F(56),fill=INK); d.text((44,100),A.role,font=F(34,False),fill=WHITE); lt.save(f"{B}/lowerthird.png")
    inputs+=["-loop","1","-t",f"{total:.2f}","-i",f"{B}/lowerthird.png"]; li=si+1
    a0,a1=t0+1.0,t0+7.0
    fc.append(f"[{last}][{li}:v]overlay=x='if(lt(t,{a0}),-w,if(lt(t,{a0+0.6}),-w+(w+90)*(1-pow(1-(t-{a0})/0.6,3)),if(lt(t,{a1}),90,90-(w+90)*pow((t-{a1})/0.5,2))))':y=820:enable='between(t,{a0},{a1+0.5})'[o3]")
    last="o3"
# 6) audio
ai=len([x for x in inputs if x=="-i"])
inputs+=["-i",f"{B}/voice_raw.wav","-i",f"{B}/music.wav","-i",f"{B}/stinger.wav"]
fc.append(f"[{ai}:a]atrim={start:.3f}:{end:.3f},asetpts=PTS-STARTPTS,highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,adelay={int(t0*1000)}|{int(t0*1000)},apad,atrim=0:{total:.3f},asplit[v1][v2]")
fc.append(f"[{ai+1}:a]atrim=0:{total:.3f},volume=0.55,afade=t=out:st={total-2.5:.2f}:d=2.5[m]")
fc.append(f"[m][v2]sidechaincompress=threshold=0.02:ratio=10:attack=40:release=600:makeup=1[md]")
fc.append(f"[{ai+2}:a]volume=0.9,apad,atrim=0:{total:.3f}[st]")
fc.append(f"[v1][md][st]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[aout]")
cmd=["ffmpeg","-y","-loglevel","error","-stats"]+inputs+["-filter_complex",";".join(fc),"-map",f"[{last}]","-map","[aout]",
     "-t",f"{total:.3f}","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-movflags","+faststart",OUTF]
open(f"{B}/final_cmd.txt","w").write(" ".join(cmd))
subprocess.run(cmd,check=True)
print("OK",OUTF,round(total,1),"s")
# 7) check frames
for name,tt in (("intro",3),("sprecher",t0+8),("termin",t0+edges[2]-start+8),("ende",t0+edges[-2]-start+6),("abspann",total-2)):
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",f"{tt:.2f}","-i",OUTF,"-frames:v","1","-vf","scale=960:-2",f"{B}/check_{name}.jpg"])
