"""Yunnan, 180 seconds. Sample-accurate chamber score."""
import numpy as np, os, warnings, pathlib
from scipy import signal,ndimage
from scipy.io import wavfile
warnings.filterwarnings('ignore',category=wavfile.WavFileWarning)
os.chdir(pathlib.Path(__file__).resolve().parent)
rng=np.random.default_rng(12)
sr=48000
S=sr//30
N=5400*S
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
def bell(f,p,d,v,pan=0,wood=False):
 t=np.arange(round(S*d))/sr
 a=2*np.pi*440*(2**((p-69)/12))*t
 x=sum(g*np.sin(a*h)*np.exp(-k*t) for h,g,k in [(1,1,3.8),(2.002,.59,7),(3.01,.20,9.8),(4.073,.11,14)])
 if wood:x=(x+.37*np.sin(a*2.71))*np.exp(-24*t)
 put(f,x*clipped(t,0,.002)*clipped(t,t[-1],t[-1]-.09),v,pan)
rows=[r.strip().split('\t') for r in open('shots.tsv')]
cuts={int(r[0]):r[5] for r in rows}
groups=[int(r[0]) for r in rows if r[7]=='1']+[5250]
# D minor pentatonic refrain. A phrase per place, phrases in bars of 4 at 120 bpm.
chords={
 'd':(26,[45,50,53,57],[62,65,69,72,74,77,81,84,86]),
 'f':(29,[41,48,53,57],[60,65,69,72,77,79,81,84,89]),
 'g':(31,[43,50,55,58],[62,67,70,74,77,79,82,86,89]),
 'a':(33,[45,52,57,60],[60,64,69,72,76,79,81,84,88]),
 'A':(33,[45,52,55,61],[61,64,69,73,76,79,81,85,88]),
 'b':(34,[46,50,53,58],[62,65,70,72,74,77,82,84,86]),
 'c':(36,[43,48,52,55],[60,64,67,72,74,76,79,84,86]),
 'D':(26,[45,50,54,57],[62,66,69,74,76,78,81,86,88])}
# Contour, groove, orchestration, and melodic density shift independently.
form=['ddfcbgcAd','bgdfgcA','dcbfgA','fbcdg','dfcbgdaA','bfcagd','gcd','dcbgaA','gbfdc','dfgc','bfgA','ddbgcA','fcbgcAd','bfcA','gbc','bcA']
# Six-bar break in the middle leaves room for softer mallets and woodwinds.

energy=[.64,.79,.94,.76,1.0,.77,.91,.59,.74,.88,.97,1.07,.86,1.04,1.10,1.15]
patterns=[[(0,0,9),(1,2,8),(2,4,14),(3.5,2,4)],
 [(0,3,10),(.75,4,4),(1.5,2,11),(2.5,0,5),(3,1,7)],
 [(0,2,22),(2,3,7),(2.5,4,6),(3,5,9)],
 [(0,5,9),(.5,4,5),(1,3,12),(2.5,2,7),(3,1,10)],
 [(0,4,33),(3,3,5),(3.5,2,5)],
 [(0,1,10),(1.5,2,6),(2,4,8),(3,3,8)],
 [(0,4,6),(.5,5,6),(1,6,11),(2,5,6),(2.5,4,5),(3,3,10)],
 [(0,4,18),(2.5,1,5),(3,2,7),(3.5,3,6)]]
tunes=['023115324','4523760','062131','50453','43270164','512234','263','470512','10532','2703','1324','616236','5742604','0632','462','666']
for i,p in enumerate([62,69,74,65,72,69]):
 f=[0,17,32,53,68,77][i]
 n('fl',f-.5,p,10 if i!=2 else 17,.96,-.12,.018,.130)
 n('cl',f-.68,p,9,.39,.21)
 bell(f,p+12,33,.32,.52)
 if i==0:attack(f,.74)
low(5,38,68,.55)
noise(0,75,.08,(1810,5900),.25)
noise(52,38,.14,(125,1420),-.19,1.7,True)
for g,part in enumerate(form):
 a,b=groups[g:g+2]
 assert b-a==60*len(part)==60*len(tunes[g]),(g,b-a,part)
 soft=g in (3,5,7,12)
 hard=g in (4,11,13,14,15)
 e=energy[g]
 if g:
  noise(a-32,33,.10*e,(430,3700),.31,2.55,True)
  noise(a,32,.105*e,(930,7200),-.44)
 for bar,name in enumerate(part):
  f=a+60*bar; bass,voicing,scale=chords[name]
  last=bar==len(part)-1
  fill=last and g in (1,2,5,10,14)
  # Bass breathes off on each fourth beat.
  low(f,bass,58 if not fill else 44,e*(.84 if soft else 1.03))
  n('cb',f-.7,bass if bass>=30 else bass+12,53,.36*e,.23,.091,.217)
  for k,p in enumerate(voicing):
   if k==3 and g==7:continue
   n('vc' if k<2 else 'vl',f-.56+.38*k,p if k!=3 else p+12,53+k,e*[.38,.27,.21,.22][k],[.4,-.44,.59,-.56][k],.22 if soft else .075,.27,rng.normal(0,.028))
  if bar==0 or hard or last:
   if g!=7:n('hn',f-.76,voicing[1],26 if bar==0 else 12,e*.41,.13,.046,.39)
   if hard:n('hn',f-.72,voicing[2],12,.31*e,-.3,.035,.165)
   attack(f,e*(1.33 if bar==0 else .89))
  if hard or not soft and bar%2:
   attack(f+30,.43*e)
  if not (g==7 and bar<3):
   for k,beat in enumerate([0,1.5,2,3.5] if (bar+g)%3!=0 else [0,1,2.5,3]):
    if fill and beat>=2.5:continue
    v=e*[.68,.32,.49,.28][k]; p=voicing[(k+bar%2)%3]; at=f+beat*15
    n('cs',at-.5,p,5.2,v,.28,.008,.122)
    if g>1:n('vs',at-.48,p+24,5.1,v*.53,-.44)
    if k%2==1:bell(at,p+24,7,.10,-.45,True)
  if hard or g in (2,6,8,9):
   for k in [1,3,5,7]:
    noise(f+7.5*k,3.7,.041*e,(4650,10500),(-1)**(k//2)*.48,3)
  for cut in range(f,f+60,15):
   if cut not in cuts:continue
   accent=1 if cut==a else .69
   fx=cuts[cut]
   pp=scale[(cut//15+g)%3+2]
   bell(cut,pp,24,e*.47*accent,.29)
   if cut!=f:n('cs',cut-.5,voicing[0],4.8,e*.38,-.28)
   if fx in ('water','wave','spring','dew','drops','dive'):
    bell(cut+3,pp+12,27,.29,-.59);bell(cut+8,pp+19,20,.155,.61)
    noise(cut,24,.074,(600,3900),-.05)
   elif fx in ('sparks','wood'):
    attack(cut,1.16)
    bell(cut,52,9,.46,.35,True)
   elif fx=='steam':noise(cut,19,.046,(1420,5700),.43)
  # Soloists enter in different registers, with a related falling answer.
  for off,k,length in patterns[int(tunes[g][bar])]:
   pos=f+off*15
   p=scale[k]
   if g==15 and bar==2:p=[76,79,81,84,86,88][int(off*2) if off<=1 else int(off*2)-1]
   if fill and off>=2.5:continue
   inst='cl' if g in (3,8) else 'ob' if g==5 else 'fl'
   if inst!='fl' and p>=78:p-=12
   v=(.84 if off==0 else .75 if length>=7 else .59)*(.7+.33*e)
   if g==7 and bar<3:
    bell(pos,p,46,1.23,-.07);bell(pos+.79,p-12,31,.41,.37)
    if off==0:n('cl',pos-.3,p-12 if p>70 else p,29,.49,.23,.089,.21)
   else:
    n(inst,pos-.68,p,length,v,-.1,.019,.105)
    if g in (1,4,6,9,11,13,14,15) or bar%2==0:
     n('vs',pos-.41,p,min(length,10),v*(.63 if hard else .43),-.47,.012,.17,-.02)
     n('cl',pos-.58,p if p<75 else p-12,length,v*.40,.26,.023,.096,.04)
    if hard:
     n('ft',pos-.58,p,min(length,5),v*.28,-.26)
     n('vs',pos-.68,p if p<76 else p-12,min(length,9),v*.49,.56,.017,.153,.04)
  if fill:
   for k in range(4):n('vs',f+45+k*3.75,scale[1+k],3,.43,-.39,.012,.054)
noise(5172,78,.136,(2300,9400),.13,2.3,True)
noise(5234,16,.235,(160,1200),-.31,1.6,True)
attack(5250,.59)
bell(5250,86,44,.8,.25)
for i,p in enumerate([81,77,74,69]):n('fl',5274+i*7.5,p,4.9,.40,-.15,.025,.139)
noise(5280,30,.153,(159,2400),.22,2,True)
low(5310,26,86,1.15)
attack(5310,1.47)
for i,p in enumerate((45,50,57,65)):
 n('vc' if i<2 else 'vl',5309.72+.22*i,p,64-i*3,.51-i*.052,(-1)**i*.5,.045,.57)
for i,p in enumerate((62,69,74)):
 n('fl',5309.4+.18*i,p,17,.94 if i==0 else .43,-.23+i*.2,.016,.66)
 n('vs',5309.3+.18*i,p,10,.62,-.54+i*.43,.01,.24)
 bell(5310+.25*i,p+12,56,.39,-.5+.52*i)
n('cl',5309.2,62,28,.62,.26,.018,.31)
n('ob',5309.1,62,15,.23,-.24,.02,.24)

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
mx*=clipped(t,5399,5358)[:,None]**1.3
mx=signal.sosfilt(signal.butter(2,27,btype='highpass',fs=sr,output='sos'),mx,axis=0)
pk=ndimage.maximum_filter1d(np.max(abs(mx),axis=1),size=3201)
mx/=np.maximum(3.4,ndimage.uniform_filter1d(pk,2401)*.86)[:,None]
mx=np.tanh(mx*1.13)*.93
print('score peak/rms',np.max(abs(mx)),np.std(mx))
wavfile.write('Yunnan.wav',sr,np.int16(mx*32767))
