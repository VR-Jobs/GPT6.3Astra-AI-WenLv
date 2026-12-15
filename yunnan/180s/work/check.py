"""Decode and compare every frame. Rendered stills come directly from the encoded movie."""
import json, os, subprocess as sp, pathlib, numpy as np,hashlib, csv, collections
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
path='../Yunnan180.mp4'
rows=list(csv.reader(open('shots.tsv',encoding='utf8'),delimiter='\t'))
admin=json.load(open('divisions.json'))
regions=[s[8] for s in rows if s[7]=='1']
assert len(regions)==len(set(regions))==16 and set(regions)==set(admin)
units=[s for s in rows if s[7]=='0']
assert len(units)==len(set(s[1] for s in units))==len(set(s[8] for s in units))==129
for key in admin:assert sorted(admin[key])==sorted(s[8] for s in units if s[9]==key)
catalog=collections.Counter('自治县' if s[8].endswith('自治县') else s[8][-1] for s in units)
assert catalog=={'市':18,'区':17,'自治县':29,'县':65},catalog
def probe(args):return json.loads(sp.check_output(['ffprobe','-v','error','-of','json']+args+[path]))
info=probe(['-show_streams','-show_chapters','-show_format'])
v,a=info['streams'][:2]
assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',5400)
assert abs(float(a['duration'])-180)<.03 and int(a['sample_rate'])==48000 and a['channels']==2
assert float(info['format']['duration'])==180 and len(info['chapters'])==18
cuts=[int(r[0]) for r in rows];assert sorted(set(cuts))==cuts and cuts[0]==0
chap=[int(r[0]) for r in rows if r[7]=='1' or r[0] in ('0','5250')]
assert [round(float(z['start_time'])*30) for z in info['chapters']]==chap
video=sp.Popen(['ffmpeg','-loglevel','error','-xerror','-i',path,'-map','0:v:0','-vf','scale=240:135:flags=area','-an','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
d=[];prev=None;dev=[]
while True:
 b=video.stdout.read(240*135*3)
 if not b:break
 y=np.frombuffer(b,dtype='uint8').astype('int16')
 d.append(round(float(abs(y-prev).mean()),3) if prev is not None else 0)
 dev.append(float(y.std()));prev=y
assert video.wait()==0 and len(d)==5400
assert min(dev)>5
starts=cuts[1:]; others=[k for k in range(1,5400) if k not in starts]
detected=[i for i,t in enumerate(d) if t>15]
reveals={int(r[0])+offset for r in rows if r[1] in ('V042','V260','V311','E2','V392') for offset in (6,7,8)}
extra=set(detected)-set(starts)
assert not (extra-reveals),sorted(extra-reveals)
assert not (set(starts)-set(detected))
qc=dict(seconds=float(v['duration']),frames=len(d),size=[v['width'],v['height']],fps=v['r_frame_rate'],codec=v['codec_name'],audio_seconds=a['duration'],sample_rate=a['sample_rate'],channels=a['channels'],chapters=len(chap),shots=len(cuts),regions=regions,counties=catalog,
  script_transitions=starts,mean_RGB_absdiff_240x135_above_15=detected,ink_to_colour_frames_above_threshold=sorted(extra & reveals),unplanned=sorted(extra-reveals),below_threshold=sorted(set(starts)-set(detected)),
  min_cut_difference=min(d[k] for k in starts),max_other_difference=max(d[k] for k in others),
  county_shot_length_frames=dict(collections.Counter(end-start for r,start,end in zip(rows,cuts,cuts[1:]+[5400]) if r[7]=='0')),
  minimum_frame_spatial_std=min(dev),flat_transitions_0_012=[i for i in others if d[i]<.012],
  video_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),score_sha256=hashlib.sha256(Path('Yunnan.wav').read_bytes()).hexdigest())
q=sp.run(['ffmpeg','-nostats','-i',path,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,check=True,text=True)
qc['audio_levels']=q.stderr.split('Summary:')[-1].split('[out#')[0].strip()
Path('QA.json').write_text(json.dumps(qc,ensure_ascii=False,indent=2))
print({k:v for k,v in qc.items() if k not in ('script_transitions','mean_RGB_absdiff_240x135_above_15')})
c=[str((x+y)//2) for x,y in zip(cuts,cuts[1:]+[5400])]
Path('../thumbs').mkdir(exist_ok=True)
sp.run(['ffmpeg','-y','-loglevel','error','-i',path,'-filter_threads','3','-vf',r'select='+ '+'.join(r'eq(n\,'+s+')' for s in c)+',scale=768:432:flags=lanczos','-fps_mode','vfr','-q:v','2','../thumbs/%03d.jpg'],check=True)
assert len(list(Path('../thumbs').glob('*.jpg')))==len(cuts)
sp.run(['ffmpeg','-y','-loglevel','error','-i','../thumbs/%03d.jpg','-vf','scale=416:234:flags=lanczos,tile=8x19:padding=3:color=0x132e2c','-frames:v','1','-q:v','2','frames.jpg'],check=True)
