import numpy as np, wave
SR=48000
def save(name,x):
    x=np.clip(x,-1,1); y=(np.stack([x,x],1)*32767).astype(np.int16) if x.ndim==1 else (x*32767).astype(np.int16)
    w=wave.open(name,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
def note(f): return 440*2**((f-69)/12)
def lp(x,a): 
    y=np.empty_like(x); s=0.0
    # one-pole lowpass via cumulative trick (vectorised approx using scipy-free filter)
    from numpy import frompyfunc
    import itertools
    out=np.zeros_like(x); prev=0.0
    for i in range(0,len(x),4800):
        seg=x[i:i+4800]; k=np.arange(len(seg))
        # exact IIR per block is slow; use moving average as gentle lowpass
        out[i:i+4800]=seg
    n=int(a); ker=np.ones(n)/n
    return np.convolve(out,ker,mode="same")
def music(dur=300):
    t=np.arange(int(dur*SR))/SR; x=np.zeros_like(t)
    chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
    bar=4.0
    for b in range(int(dur/bar)+1):
        ch=chords[b%4]; s=int(b*bar*SR); e=min(len(t),int((b*bar+bar+1.0)*SR))
        if s>=len(t): break
        tt=t[s:e]-b*bar; env=np.minimum(1,tt/1.2)*np.exp(-np.maximum(0,tt-bar)*3)
        for m in ch:
            f=note(m); x[s:e]+=0.06*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt+0.5))
        f=note(ch[0]-12); x[s:e]+=0.08*env*np.sin(2*np.pi*f*tt)
        # soft arpeggio plucks (8th notes)
        for k in range(8):
            ps=s+int(k*0.5*SR); pe=min(len(t),ps+int(0.6*SR))
            if ps>=len(t): break
            pt=t[ps:pe]-t[ps]; m=ch[k%3]+12
            x[ps:pe]+=0.035*np.exp(-pt*5)*np.sin(2*np.pi*note(m)*pt)
        # soft pulse
        for k in range(4):
            ps=s+int(k*SR); pe=min(len(t),ps+int(0.15*SR))
            if ps<len(t): pt=t[ps:pe]-t[ps]; x[ps:pe]+=0.05*np.exp(-pt*30)*np.sin(2*np.pi*60*pt)
    x=lp(x,6)
    fade=np.minimum(1,t/2)*np.minimum(1,(dur-t)/3); return x*fade*0.9
def stinger(dur=3.0):
    t=np.arange(int(dur*SR))/SR; rng=np.random.default_rng(1)
    n=rng.standard_normal(len(t)); n=lp(n,40)-lp(n,400)
    wh=n*np.exp(-((t-0.8)/0.35)**2)*1.5
    hit=np.zeros_like(t); h0=int(1.05*SR); ht=t[h0:]-t[h0]
    for m,a in ((45,0.35),(57,0.25),(64,0.18),(69,0.15),(76,0.1)):
        hit[h0:]+=a*np.exp(-ht*1.6)*np.sin(2*np.pi*note(m)*ht)
    hit[h0:]+=0.5*np.exp(-ht*12)*np.sin(2*np.pi*55*ht*(1+np.exp(-ht*20)))
    x=wh+hit; return x/np.max(np.abs(x))*0.8
if __name__=="__main__":
    save("../build/music.wav",music()); save("../build/stinger.wav",stinger()); print("ok")
