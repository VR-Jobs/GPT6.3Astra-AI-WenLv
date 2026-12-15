#!/usr/bin/env python3
"""Build a bilingual travel film project from an editorial brief, in its own directory."""
import argparse, csv, json, os, re, subprocess as sp, tempfile
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED

HERE=Path(__file__).resolve().parent
REF=[0,42,74,104,118,124,132,147,165,181,198,216,231,248,266,276,288,297,310,324,334,346,356,365,378,387,394,404,413,422,432,438,447,455,464,471,477,483,536,607]

def require(ok, msg):
    if not ok: raise SystemExit(msg)

def write(path, data):
    Path(path).write_text(data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def pair(p):
    require(isinstance(p,list) and len(p)==2 and all(isinstance(v,str) and v.strip() and not re.search(r'[\x00-\x1f]',v) for v in p),f'Need [zh,en] on one line: {p}')

def lengths(b):
    body=b['body']
    if b.get('seconds')=='ref' or (b.get('seconds')==20 and len(body)==36):
        require(len(body)==36,'ref requires 36 body shots plus hero, reveal and returning hero')
        cuts=REF if b['seconds']=='ref' else [round(f*600/607) for f in REF]
        return [y-x for x,y in zip(cuts,cuts[1:])]
    seconds=b.get('seconds',180)
    require(isinstance(seconds,int) and seconds>=10,'seconds must be an integer >=10 or "ref"')
    total=30*seconds
    h=min(90,round(2*seconds))
    r=min(60,round(1.5*seconds))
    left=total-h*2-r
    base=[45 if s.get('chapter') else 30 for s in body]
    require(left>=sum(base),f'Need {(sum(base)+h*2+r)/30:.1f}s at current bookend lengths. For fixed 90/60/90 use at least {max(45,(sum(base)+269)//30)}s or split into volumes.')
    # Give the first extra half-beats to details, then vary holds across all shots.
    slots,tail=divmod(left-sum(base),15)
    first=[i for i,s in enumerate(body) if not s.get('chapter')]
    def add(indices,n):
        for k,i in enumerate(indices):
            base[i]+=15*(round((k+1)*n/len(indices))-round(k*n/len(indices)))
    n=min(len(first),slots)
    add(first,n)
    add(range(len(base)),slots-n)
    base[-1]+=tail
    return [h,*base,r,h]

def stamp(f):
    ms=round(f*1000/30)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def plan(b):
    pair(b['place'])
    require(b['level'] in ('city','province','country'),'level: city | province | country')
    require(b['scope'] in ('complete','selection') and b['body'] and b['units'] and b['basis'].strip(),'missing scope, body, units or basis')
    units={u['id']:u for u in b['units']}
    require(len(units)==len(b['units']),'duplicate unit ID')
    for key,u in units.items():
        pair(u['name'])
        require(key and u['source'].strip(),f'Missing source for {key}')
    counts=Counter(s['unit'] for s in b['body'])
    extra=counts.keys()-units.keys()
    missing=units.keys()-counts.keys()
    require(not extra and not missing,f'missing={sorted(missing)} unknown={sorted(extra)}')
    shots=[b['hero'],*b['body'],b['reveal'],b['hero']]
    require(len(set(s['asset'] for s in shots[:-1]))==len(shots)-1,'Use a distinct asset for each scene. Only the hero repeats.')
    durations=lengths(b)
    timeline=[]
    f=0
    for i,(s,d) in enumerate(zip(shots,durations)):
        hero=i in (0,len(shots)-1)
        reveal=i==len(shots)-2
        label=b['place'] if hero else ['这里是','THIS IS'] if reveal else s['title']
        pair(label)
        for k in ('visual','action'): pair(s[k])
        a=s['asset']
        crest=s.get('crest',.468)
        fx=s.get('fx','none')
        require(re.fullmatch(r'[A-Za-z0-9_-]+\.(png|mp4|mov)',a) and .25<=crest<=.65 and s['source'].strip(),f'Check asset, source or crest: {a}')
        require(fx in 'none mist light water drops steam glint gulls snow sparks flower'.split(),f'Unknown effect {fx}')
        place=b['place'] if hero or reveal else units[s['unit']]['name']
        z,e=[x+' · '+y if x!=y else x for x,y in zip(b['place'],place)]
        tz,te=s['visual']
        mz,me=s['action']
        prompts=[
          f'{z}。{tz}。单幅电影摄影，16:9 满版。主体从底边延伸到两侧，轮廓形成向上凸的弧，顶点在画宽 50%、画高 47%。上部 38% 低细节，给两行字幕留白。保留自然纹理、真实比例与透视。不要文字、拼贴、边框、水印、虚构地标或多余肢体。',
          f'{e}. {te}. Single full-bleed 16:9 cinematic frame. A convex silhouette rises from both lower corners to an apex at x 50%, y 47%. Keep the top 38% quiet for two lines of type. Natural texture, scale and perspective. No text, collage, border, watermark, invented landmarks or extra limbs.']
        motion=[f'{mz}。30 fps，剪入 {d} 帧。保持弧顶稳定，保留运动惯性，直接切出。禁止变形、闪烁或画内转场。',
                f'{me}. 30 fps, use {d} frames. Keep the crest steady and preserve momentum through the hard cut. No morphing, flicker or baked-in transition.']
        if hero:
            require(not re.search(r'切到|切至|硬切|切入|转场到|cut to|cut into|transition to',mz+' '+me,re.I),'Keep hero.action continuous. Move the opening cut to hero.opening_exit.')
            if i==0:
                target=b['body'][0]['title']
                pair(target)
                exit_cue=s.get('opening_exit',[f'按弧顶硬切到「{target[0]}」',f'Match cut to {target[1]}'])
                pair(exit_cue)
            else:
                exit_cue=['保持方向和速度，顺接片头的下一帧','Continue into the opening frame at unchanged speed and direction']
            motion=[f'{mz}。30 fps，取 {d} 帧。{exit_cue[0]}。禁止变形、闪烁或画内转场。',
                    f'{me}. 30 fps, use {d} frames. {exit_cue[1]}. No morphing, flicker or baked-in transition.']
            motion=[m+t for m,t in zip(motion,[f' 录成连续 {durations[-1]+durations[0]} 帧，前 {durations[-1]} 帧放片尾，余段放片头。',f' Shoot a continuous {durations[-1]+durations[0]} frames. Put the first {durations[-1]} at the end and the rest at the opening.'])]
        timeline.append(dict(id=i+1,start=f,end=f+d,unit='' if hero or reveal else s['unit'],title=label,asset=a,source=s['source'],crest=crest,fx=fx,dark=int(bool(s.get('dark'))),kind=2 if hero or reveal else int(bool(s.get('chapter'))),image=prompts,motion=motion))
        f+=d
    write('timeline.json',timeline)
    write('frames.txt',str(f))
    write('shots.tsv',''.join('\t'.join(map(str,[s['start'],s['asset'].removesuffix('.png'),s['crest'],*s['title'],s['fx'],s['dark'],s['kind']]))+'\n' for s in timeline))
    with open('coverage.csv','w',encoding='utf-8-sig',newline='') as out:
        csvout=csv.writer(out)
        csvout.writerow(['scope','id','zh','en','shot_ids','source'])
        for key,u in units.items(): csvout.writerow([b['scope'],key,*u['name'],' / '.join(str(s['id']) for s in timeline if s['unit']==key),u['source']])
    for j,lang in enumerate(('zh','en')):
        write(lang+'.srt',''.join(f"{s['id']}\n{stamp(s['start'])} --> {stamp(s['end'])}\n{s['title'][j]}\n\n" for s in timeline))
        write('prompts-'+lang+'.md','\n'.join(f"## {s['id']:03}  {s['title'][j]}  [{s['start']}, {s['end']})\n\n{s['asset']}\n\n{s['image'][j]}\n\n{s['motion'][j]}\n" for s in timeline))
    print(b['place'][0],b['scope'],len(units),'units,',len(timeline),'shots,',f,'frames',flush=True)
    return timeline

def run(*cmd):
    sp.run(cmd,check=True)

def render(b,t):
    src={Path('assets',s['asset']) for s in t}
    if Path('originals').is_dir():
        src.update(x for x in Path('originals').rglob('*') if x.is_file() and x.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.mp4','.mov','.wav','.flac','.aif','.mp3','.m4a','.svg','.exr'})
    require(all(Path.cwd() in x.resolve().parents and not x.is_symlink() for x in src),'Only self-contained assets allowed')
    require(all(x.is_file() and not x.is_symlink() for x in src),'Missing or linked assets: '+str([x.name for x in src if not x.is_file() or x.is_symlink()]))
    fonts='/System/Library/Fonts/Supplemental/'
    for k,name in [('ZH_FONT','Songti.ttc'),('EN_FONT','DIN Condensed Bold.ttf')]:
        os.environ.setdefault(k,fonts+name)
        require(Path(os.environ[k]).is_file(),f'Set {k} to a local font path')
    os.environ.setdefault('FONT_INDEX','4' if os.environ['ZH_FONT'].endswith('Songti.ttc') else '0')
    n=t[-1]['end']
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        exe=str(Path(tmp,'compose').resolve())
        flags=sp.check_output(['pkg-config','--cflags','--libs','cairo','cairo-ft','freetype2'],text=True).split()
        run(os.getenv('CXX','c++'),'-std=c++17','-pthread','-O3',HERE/'compose.cpp',*flags,'-o',exe)
        if 'music_credit' in b:
            require(b['music_credit'].strip() and Path('assets/music.wav').is_file(),'Provide music.wav and credit')
            sound='assets/music.wav'
            require(not Path(sound).is_symlink(),'music.wav must be self-contained')
            src.add(Path(sound))
            require(float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',sound]))>=n/30-.001,'music.wav too short')
        else:
            from score import compose
            sound=tmp+'/score.wav'
            compose(t,b['place'][1],sound)
        film=tmp+'/film.mp4'
        with sp.Popen([exe],stdout=sp.PIPE) as p:
            enc=sp.run(['ffmpeg','-v','error','-f','rawvideo','-pixel_format','bgr0','-video_size','1920x1080','-framerate','30','-i','pipe:0','-i',sound,'-map','0:v','-map','1:a','-t',str(n/30),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','6','-preset','fast','-crf','17','-force_key_frames',','.join(f"{s['start']/30:.6f}" for s in t),'-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',film],stdin=p.stdout)
            p.stdout.close()
            require(p.wait()==enc.returncode==0,'Render failed')
        report=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,codec_name,width,height,avg_frame_rate,duration,nb_read_frames','-of','json',film]))
        v,a=report['streams']
        require((v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(1920,1080,'30/1',n) and a['codec_type']=='audio' and abs(float(a['duration'])-n/30)<.05,'A/V check failed')
        run('ffmpeg','-v','error','-xerror','-i',film,'-f','null','-')
        pick='+'.join(f"eq(n\\,{(s['start']+s['end'])//2})" for s in t)
        run('ffmpeg','-y','-v','error','-i',film,'-vf',f'select={pick},scale=320:180,tile=6x{(len(t)+5)//6}:padding=3','-frames:v','1','-q:v','2','board.jpg')
        os.replace(film,'film.mp4')
        write('probe.json',report)
    with ZipFile('project.zip','w',allowZip64=True) as z:
        for x in sorted(src): z.write(x,x,ZIP_STORED)
        for x in ('brief.json','timeline.json','frames.txt','shots.tsv','coverage.csv','zh.srt','en.srt','prompts-zh.md','prompts-en.md','probe.json','board.jpg','making-zh.md','making-en.md','credits.md','generation-log.json'):
            if Path(x).is_file(): z.write(x,x,ZIP_DEFLATED)
        for x in ('film.py','score.py','compose.cpp'):
            z.write(HERE/x,'scripts/'+x,ZIP_DEFLATED)
        z.writestr('REBUILD.txt','Python 3.10+, NumPy, FFmpeg/ffprobe (libx264), C++17, pkg-config, Cairo, FreeType.\nRun from this directory: python3 scripts/film.py render\nFonts: Songti.ttc (index 4), DIN Condensed Bold.ttf on macOS. Override ZH_FONT, EN_FONT and FONT_INDEX where needed.\n')
    print('Verified film.mp4 and packaged project.zip (MP4 separate)')

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('command',choices=['plan','render'])
    opt=args.parse_args()
    b=json.loads(Path('brief.json').read_text(encoding='utf8'))
    t=plan(b)
    if opt.command=='render': render(b,t)
