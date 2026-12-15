"""Render the original chamber score, including the caesura at frame 483."""
import numpy as np, os, warnings, pathlib
from scipy import signal,ndimage
from scipy.io import wavfile
warnings.filterwarnings('ignore',category=wavfile.WavFileWarning)
os.chdir(pathlib.Path(__file__).resolve().parent)
rng=np.random.default_rng(12)
sr=48000
S=sr//30
N=607*S
mx=np.zeros((N,2))
bank={}
def clipped(t,a,b):return np.clip((t-a)/(b-a),0,1)
for f in sorted(pathlib.Path('orchestra').glob('*.wav')):
 rate,x=wavfile.read(f)
 x=x.astype(np.float64)
 if x.ndim>1:x=x.mean(axis=1)
 x=x[:rate*4]
 x-=np.mean(x)
 e=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(x**2,int(rate*.019))))
 start=max(0,np.argmax(e>np.max(e)*.10)-int(.011*rate))
 x=x[start:]/np.max(e)
 bank.setdefault(f.stem[:2],{})[int(f.stem[2:])]=(x,rate)
def put(s,x,vol,pan=0):
 a=round(s*S)
 b=min(N,a+len(x)); i=max(a,0)
 if b<=i:return
 mx[i:b]+=vol*x[i-a:b-a,None]*np.sqrt([1-pan,1+pan])
def n(inst,f,p,d,v,pan=0,att=.009,rel=.085,detune=0):
 k=min(bank[inst],key=lambda i:abs(i-p))
 x,r=bank[inst][k]
 t=np.arange(int((d/30+rel)*sr))/sr
 u=t*r*2**((p-k+detune)/12)
 y=np.interp(u,np.arange(len(x)),x,right=0)
 env=clipped(t,0,att)**.72*clipped(t,d/30+rel,d/30)**1.55
 put(f,y*env,v,pan)
def noise(f,d,v,fr,pan,rate=1.6,up=False):
 t=np.arange(round(S*d))/sr
 z=rng.standard_normal(t.size)
 z=signal.sosfilt(signal.butter(2,fr,fs=sr,btype='band',output='sos'),z)
 env=(np.linspace(0,1,len(z)) if up else np.linspace(1,0,len(z)))**rate
 put(f,z/z.std()*env*clipped(t,0,.018)*clipped(t,t[-1],t[-1]-.066),v,pan)
def low(f,b,d,v):
 t=np.arange(round(S*d))/sr
 hz=440*2**((b-69)/12)
 a=np.sin(np.pi*2*hz*t)+.18*np.sin(np.pi*4*hz*t)
 env=clipped(t,0,.047)*clipped(t,d/30,d/30-min(d*.012,.40))*(.7+.3*np.exp(-4*t))
 put(f,a*env,v)
def attack(f,v):
 t=np.arange(sr)/sr
 z=np.sin(2*np.pi*(45*t+3.2*(1-np.exp(-20*t))))*np.exp(-7*t)*clipped(t,0,.006)
 put(f,z,v)
 noise(f,7,.083*v,(145,1550),.12)
cuts=[int(r.split('\t')[0]) for r in open('shots.tsv')]
# Woodwind call, answered by divisi strings.
notes=[62,69,74,65,72,69,62,74,72,69,77,76,72,69,67,74,70,79,77,72,69,72,77,76,77,74,70,74,79,76,72,76,76,81,84,86,88,89]
accents=[0,3,6,10,14,19,24,28,32,37]
for j,(f,p) in enumerate(zip(cuts,notes)):
 gap=cuts[j+1]-f
 strong=j in accents
 d=[10.2,9.2,10,7.5][j] if j<4 else min(gap*.64,8.2)
 if j==37:d=3.6
 v=(1.10 if strong else .94)*(.96 if j<10 else .86)
 n('fl',f-.68,p,d+.5,v*.89,-.075,.014,.061 if j>13 else .115)
 if j>1:n('ft',f-.65,p,min(d,4)+.45,v*(.21 if j<12 else .42),-.24,detune=-.034)
 if j<20 or strong:
  n('cl',f-.87,p if p<77 else p-12,d+.45,v*(.49 if j<10 else .37),.17,.023,.08,.038)
 if j in (0,1,3,6,10,14,19,24,32):
  n('ob',f-.7,p if p<78 else p-12,d,.17,.13,.028,.064)
 if j>=6:
  level=min(.85,.14+(j-6)*.036)
  n('vs',f-.57,p,d+.1,level,-.43,.012,.22,-.01)
  n('vs',f-.42,p-12 if p>71 else p,d+.58,level*.64,.63,.02,.11,.05)
  if j>13:
   n('vl',f-.9,p-12 if p>77 else p,d,level*.43,.22,.023,.072,-.069)
  if strong:attack(f,.56+j*.016)
# Bass, horns and widening strings
for j,(a,b,base,chord) in enumerate([
 (68,132,26,[45,50,53,57]),(132,198,26,[45,50,53,57]),(198,266,29,[41,48,53,57]),
 (266,324,31,[43,50,58,62]),(324,378,29,[41,48,57,60]),
 (378,413,34,[46,53,58,62]),(413,447,36,[48,55,60,64]),(447,483,33,[45,52,57,61]),
 (535,604,26,[45,50,57,65])]):
 d=b-a
 lev=[.42,.62,.78,.81,.95,1.04,1.05,1.19,1.18][j]
 low(a,base,d+2,lev*1.08)
 n('cb',a-.8,base,d-2,lev*.53,.17,.13,.2)
 for k,p in enumerate(chord):
  n('vc' if k<2 else 'vl',a-.5+k*.26,p,d-(1 if j!=8 else 16),lev*[.45,.33,.27,.34][k],[.36,-.34,.58,-.5][k],.24 if j==0 else .062,.23 if j!=8 else .55)
 if j>0:
  n('hn',a-.85,chord[1],min(10,d-1),.52*lev,.09,.028,.28)
  if j>=4:n('hn',a-.4,chord[2],min(10,d-1),.31*lev,-.22,.045,.21)
 for m,f in enumerate([f for f in cuts if a<=f<b]):
  if j==0 or j==8:continue
  p=chord[0] if m%2==0 else chord[1]
  n('cs',f-.7,p,4.3,lev*(.82 if m%2==0 else .50),.32)
  n('vs',f-.66,chord[2+(m%2)]+12,4.2,lev*.38,-.52)
  if j<6 and m%2==0:
   n('cs',f-.59,base+12,5.2,lev*.55,-.25)
noise(32,43,.21,(90,690),-.24,2.3,True)
noise(74,30,.105,(110,940),.28,2)
noise(406,77,.16,(2400,10300),.18,2.6,True)
noise(467,17,.20,(130,1450),-.2,1.6,True)
attack(483,.42)
for a,p,d in [(505,81,4.5),(512,77,5),(519,74,5),(526,69,6)]:
 n('fl',a,p,d,.235,-.14,.032,.11)
noise(513,24,.143,(160,2300),.08,2,True)
for i,p in enumerate((62,69,74)):
 n('fl',535.4+.18*i,p,15,1.08 if i==0 else .45,-.23+i*.2,.016,.61)
 n('vs',535.3+.18*i,p,10,.59,-.54+i*.43,.01,.23)
n('cl',535.2,62,12,.57,.26,.018,.31)
n('ob',535.1,62,12,.23,-.24,.02,.24)
attack(536,1.28)
# Stereo room. Independent diffuse tails, early reflections and crossfeed.
direct=mx.copy()
for ch in (0,1):
 t=np.arange(int(sr*2.45))/sr
 rv=rng.standard_normal(len(t))*np.exp(-t*3.25)*clipped(t,.037,.09)
 rv=signal.sosfilt(signal.butter(2,[155,6750],fs=sr,btype='bandpass',output='sos'),rv)
 rv=rv/np.sqrt((rv**2).sum())*.187
 for delay,v in zip([.021,.044,.064,.093,.136],[.11,.14,.087,.065,.048]):
  rv[int((delay+.003*ch)*sr)]+=v
 mx[:,ch]+=signal.fftconvolve(direct[:,ch]*.67+direct[:,1-ch]*.33,rv)[:N]
t=np.arange(N)/S
mx*=clipped(t,606,561)[:,None]**1.3
mx=signal.sosfilt(signal.butter(2,27,btype='highpass',fs=sr,output='sos'),mx,axis=0)
pk=ndimage.maximum_filter1d(np.max(abs(mx),axis=1),size=3201)
mx/=np.maximum(3.4,ndimage.uniform_filter1d(pk,2401)*.86)[:,None]
mx=np.tanh(mx*1.13)*.93
print('score peak/rms',np.max(abs(mx)),np.std(mx))
wavfile.write('Yunnan.wav',sr,np.int16(mx*32767))
