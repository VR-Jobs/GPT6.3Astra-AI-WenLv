"""Regenerate the static companion and both pairs of text guides from film.js."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
site = root / 'docs'
def read(name):
    return (root/'tools/lang'/name).read_text(encoding='utf8').strip()

data = json.loads((site/'film.js').read_text(encoding='utf8').split(' = ',1)[1].strip().rstrip(';'))
long, short = data['180']['shots'], data['20']['shots']
def keyed(name,delimiter):
    rows = [s.split(delimiter,1) for s in read(name).splitlines()]
    result = dict(rows)
    assert len(result)==len(rows)
    return result

plates = {k:v.split('|') for k,v in keyed('plates.zh',' ').items()}
motion = keyed('motion.txt','|')
short_en = keyed('short.en',' ')
steps = [s.strip().split('\n',1) for s in re.split('^# ',read('steps.en'),flags=re.M)[1:]]
assert len(steps)==17 and len(short_en)==39
assert data['plates'].keys()==plates.keys() and len(plates)==57
single = '为云南文旅片生成一张电影质感的写实静帧，16:9 横向满幅。一个主体从下方隆起，呈宽阔凸弧，最高点约在画宽 50%、画高 46% 处，两侧落到画高 70% 处。用材质纹理和掠射光塑造体积。上方 42% 留出干净空间。不要文字、边框、标志、图形、拼贴或字幕。'
triple = '生成一张宽高比为 16:27 的竖向摄影三联图。三张独立的 16:9 横向满幅电影照片上下排列，严格等高，在高度的三分之一和三分之二处直接分界。不要白线、边框、文字或字幕。三张照片为云南文旅片的形状匹配剪辑而拍。每格主体从下方隆起，呈行星地平线般的平滑宽弧。弧顶在该格画宽 50%、画高 47% 处，两端落到画高 70%。主体填满下半幅，在左右两边与底边裁切。上方 45% 保持空旷，只留简洁的氛围背景，不要太阳或干扰细节。色彩饱和透亮，质感细腻写实，以强烈侧逆光擦亮轮廓。'
translated = {}
for k,parts in plates.items():
    original=data['plates'][k].splitlines()
    if len(parts)==1:
        assert k in 'ABCDP'
        translated[k]=parts[0]
    else:
        assert len(parts)==3 and len(original)==(4 if k.startswith('V') else 5)
        text=[triple]+[c+'格　'+v for c,v in zip('上中下',parts)]
        if len(original)==5:
            text.append('三格都要简洁优美，具有真实电影静帧的质感。保留居中的拱形构图。无边框、无文字、无数字，竖向三联排版。')
        translated[k]='\n'.join(text)
def title(s):
    return s['en'].title().replace("'Er","'er").replace('Ning\'er',"Ning’er").replace("Pu'er","Pu’er").replace("Yao'An","Yao’an").replace('-The-', '-the-')

regions = dict(zip(dict.fromkeys(s['region'] for s in long),[
    'Opening','Kunming','Zhaotong','Qujing','Wenshan','Honghe','Yuxi','Xishuangbanna','Pu’er',
    'Lincang','Dehong','Baoshan','Chuxiong','Dali','Lijiang','Nujiang','Diqing','End title','Closing']))
ethnic = dict(zip('彝 苗 回 瑶 傣 哈尼 拉祜 佤 布朗 纳西 白 普米 独龙 怒 傈僳 壮 景颇 藏'.split(),
                  'Yi Miao Hui Yao Dai Hani Lahu Wa Blang Naxi Bai Pumi Dulong Nu Lisu Zhuang Jingpo Tibetan'.split()))
def full_name(zh,base):
    if zh=='云南省':return 'Yunnan Province'
    if zh.endswith('区'):return base+' District'
    if zh=='芒市':return 'Mangshi'
    if zh.endswith('市'):return base.removesuffix(' City')+' City'
    if '自治' in zh:
        names=[ethnic[m] for m in re.findall('('+'|'.join(ethnic)+')族',zh)]
        assert names
        groups=' and '.join([', '.join(names[:-1]),names[-1]]) if len(names)>1 else names[0]
        return base+' '+groups+' Autonomous '+('County' if zh.endswith('县') else 'Prefecture')
    return base.removesuffix(' County')+' County'
def en_area(s):
    if not s['area']:return ''
    r=s['region']
    if r==s['area']:return full_name(r,regions[r])
    return full_name(s['area'],title(s).split(' · ')[0])

full_en = {k:(full_name(k,v) if k.endswith(('市','州')) else v) for k,v in regions.items()}
out = dict(plates=translated,regions=regions,areas=full_en,prefix=single)
common = 'Use realistic materials, subtle tonal variation and side lighting. Fill the frame. No lettering, border, logo or watermark.'
arc = 'Bring the subject up from below and extend it past both sides in a broad convex arc. Centre the crest at x=50%, about 46% from the top, descending to 70% at either edge. Leave the upper 45% clear.'
for v in ('180','20'):
    rows=data[v]['shots']
    result=[]
    for i,s in enumerate(rows):
        key=s['plate']
        en=title(s)
        if v=='180':
            panel=plates[key]
            if len(panel)==1:
                prompt=translated['A' if key=='P' else key]
            else:
                index='上中下'.index(s['cell'][0])
                assert s['prompt'].split('\n\n')[-1]==data['plates'][key].splitlines()[index+1].split(': ',1)[1].strip()
                prompt=single+'\n\n'+panel[index]
            body,end=s['motion'].rsplit('在第 ',1)
            assert end.startswith(str(s['end'])+' 帧')
            move=' '.join(motion[q] for q in body.split('。') if q)
            cut= ('cut to “'+title(rows[i+1])+'”.' if i+1<len(rows) else 'loop back to the opening “Yunnan”.')
            move+=f" At frame {s['end']}, {cut}"
            item=dict(en=en,area=en_area(s),prompt=prompt,motion=move)
        else:
            prompt,move,check=short_en[str(i+1).zfill(2)].split('|')
            if i+1 not in (7,39):
                intro='Create a single photorealistic 16:9 landscape film still. '
                if '凸弧' in s['prompt']:intro+=arc+' '
                prompt=intro+prompt+' '+common
            item=dict(en=en,area='',prompt=prompt,motion=move,check=check)
        result.append(item)
    out[v]=dict(shots=result,steps=steps[:6] if v=='180' else steps[6:])
    assert len(out[v]['steps'])==len(data[v]['steps'])
    assert len(rows)==(148 if v=='180' else 39)
    print(v,len(result),len(out[v]['steps']))
(site/'languages.js').write_text('const translations = '+json.dumps(out,ensure_ascii=False,indent=2)+';\n',encoding='utf8')

def clock(frame):
    return f'{frame//1800:02}:{frame//30%60:02}:{frame%30:02}'
for v in ('180','20'):
    for en in (True,False):
        def tr(zh,eng):
            return eng if en else zh
        steps_now=out[v]['steps'] if en else data[v]['steps']
        rows=data[v]['shots']
        text=[tr('这里是云南','This Is Yunnan')+f' · {v}s · {len(rows)} '+tr('镜','shots'),
              tr('时间码为分、秒、帧，每秒 30 帧。出点归下一镜。生成原词为英文，中文为译文。','Timecode is minutes, seconds and frames at 30 fps. Out-points are exclusive. The original image requests are in English.'),
              tr('制作流程','Production guide')]
        for i,(t,body) in enumerate(steps_now):
            if not en:body=re.sub('“Create one cinematic.*?”','“'+single+'”',body).replace('实际三联生成提示词在附录','三联图提示词译文在附录')
            text.extend([f'{i+1:02}  {t}',body])
        text.append(tr('逐镜详解','Shot guide'))
        used=set()
        for s,x in zip(rows,out[v]['shots']):
            key=s['plate']
            used.add(key)
            if key=='P':used.add('A')
            label=tr('底图 A · 另见附录 P 的编辑指令','Plate A · see P in the appendix for the edit') if v=='180' and key=='P' else tr('单镜复做或复用指令','Single-shot recreation or reuse')
            cell=tr(s['cell'],dict(上格='top',中格='middle',下格='bottom',单幅='single')[s['cell']])
            line=[s['id']+'  '+tr(s['title'],x['en']),clock(s['start'])+' – '+clock(s['end'])+f" · {key}.png · {cell} · "+tr('弧顶 ','crest ')+s['y']]
            if s['area']:line.append(tr(s['area'],x['area']))
            line.extend([label,tr(s['prompt'],x['prompt']) if v=='20' else tr(x['prompt'],s['prompt']),tr('运镜与剪辑','Camera and editing'),tr(s['motion'],x['motion'])])
            if 'check' in s:line.extend([tr('画面检查','Quality check'),tr(s['check'],x['check'])])
            text.append('\n'.join(line))
        text.append(tr('附录 · 完整生成提示词中译，P 以 A 为参考图','Appendix · Original generation prompts. Use A as the reference for P.'))
        text.extend(k+'.png\n'+tr(translated[k],data['plates'][k]) for k in sorted(used))
        (site/f"guide-{v}-{'en' if en else 'zh'}.txt").write_text(re.sub(r' +\n', '\n', '\n\n'.join(text)+'\n'),encoding='utf8')
