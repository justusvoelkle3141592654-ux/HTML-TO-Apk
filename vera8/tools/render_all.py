import sys, subprocess, os
from multiprocessing import Pool
from content import SECTIONS, INTRO_SEC
import scenes, introoutro
from gfx import W,H,FPS
OUT=os.path.join(os.path.dirname(__file__),"..","build","scenes")
def enc(path,dur,fn):
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-threads","1",path],stdin=subprocess.PIPE)
    n=int(round(dur*FPS))
    for i in range(n): p.stdin.write(fn(i/FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait(); return path
def job(a):
    kind,sid,dur,scale,gofs=a
    path=os.path.join(OUT,f"{sid}.mp4")
    if kind=="intro": return enc(path,dur,introoutro.intro)
    if kind=="outro": return enc(path,dur,introoutro.outro)
    c=scenes.build(sid,dur,scale)
    return enc(path,dur,lambda t: scenes.render_frame(c,t,t+gofs))
if __name__=="__main__":
    # optional: durations json {sid: seconds} for exact re-render in part 2
    import json
    exact=json.load(open(sys.argv[1])) if len(sys.argv)>1 else {}
    jobs=[("intro","intro",INTRO_SEC,1,0),("outro","outro",6.0,1,0)]
    g=0
    for s in SECTIONS:
        est=len(s["text"].split())/scenes.WPS+1
        if s["id"] in exact: dur=exact[s["id"]]+1.5; scale=exact[s["id"]]/est
        else: dur=est*1.5+4; scale=1.0
        jobs.append(("scene",s["id"],dur,scale,g)); g+=dur
    only=os.environ.get("ONLY")
    if only: jobs=[j for j in jobs if j[1] in only.split(",")]
    jobs.sort(key=lambda j:-j[2])
    with Pool(4) as p:
        for r in p.imap_unordered(job,jobs): print("done",r,flush=True)
