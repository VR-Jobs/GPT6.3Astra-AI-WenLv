"""Original synthesized chamber sketch. 1600 samples per frame."""
import hashlib
import wave
import numpy as np

def compose(shots,place,out):
    sr=48000
    n=shots[-1]['end']*1600
    rng=np.random.default_rng(int(hashlib.sha256(place.encode()).hexdigest()[:8],16))
    x=np.zeros((n,2),np.float32)
    scale=np.array([0,2,3,7,9,12,14,15])
    tune=rng.choice([0,1,2,3,4,5],8)
    tune[-1]=0
    def note(at,midi,d,vol,pan=0,pad=False,drum=False):
        start=int(at*1600)
        length=min(n-start,int(sr*d))
        if length<=0:return
        t=np.arange(length)/sr
        a=2*np.pi*440*2**((midi-69)/12)*t
        if drum:
            z=np.sin(2*np.pi*(49*t+3*(1-np.exp(-24*t))))*np.exp(-8*t)
            z+=.12*rng.standard_normal(length)*np.exp(-65*t)
        elif pad:
            z=(np.sin(a)+.58*np.sin(a*1.004)+.23*np.sin(a*2))*(1-np.exp(-7*t))*np.exp(-.46*t)
        else:
            z=(np.sin(a)+.42*np.sin(a*2.003)*np.exp(-3*t)+.16*np.sin(a*3.04)*np.exp(-6*t))*np.exp(-3*t)
        z*=vol*np.minimum(1,250*t)*np.minimum(1,(length/sr-t)*(3 if pad else 15))
        x[start:start+length]+=z[:,None]*np.sqrt([1-pan,1+pan])
    last=shots[-2]['start']
    for bar,k in enumerate(range(0,last,60)):
        root=[38,34,41,36,38,41,43,45][bar%8]
        for offset in (0,7,12):note(k,root+offset,2.7,.083,(offset-6)/14,True)
        if k>0:note(k,0,.8,.28,drum=True)
        for beat in range(4):
            j=4*bar+beat
            if k+15*beat>=last or beat==3 and bar%2==1:continue
            note(k+15*beat,62+scale[(tune[j%8]+bar//4)%7],1.45,.16 if not beat else .084,(-1)**beat*.32)
    for s in shots[1:-2]:
        k=s['start']
        if s['kind']==1 or k%15!=0:
            note(k,74+rng.choice(scale[:4]),.6,.085,.35)
        if s['kind']==1: note(k,0,.7,.19,drum=True)
    for index,s in enumerate(shots[-2:]):
        for p in ([45,52,64] if not index else [38,45,50,62]):
            note(s['start'],p,3.3,.14,pad=True)
        note(s['start'],76 if not index else 74,2.8,.24)
    x=np.tanh(x*1.32)
    x*=.82/max(.001,np.max(abs(x)))
    x[-18000:]*=np.linspace(1,0,18000)[:,None]
    with wave.open(str(out),'wb') as w:
        w.setparams((2,2,sr,0,'NONE','NONE'))
        w.writeframes((x*32767).astype('<i2').tobytes())
