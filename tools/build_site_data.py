"""Run after editing the guides, timelines or stills. Requires Python 3.9+."""
import json
from pathlib import Path
import re
import shutil

root = Path(__file__).resolve().parents[1]
site = root / 'docs'
work = root / 'yunnan/180s/work'
read = lambda f: f.read_text(encoding='utf8')
plates = {}
for src in ('prompts.txt','new-prompts.txt'):
    parts = re.split(r'^([A-P]|V\d\d)\.png[^\n]*\n', read(work/src), flags=re.M)
    for key, value in zip(parts[1::2], parts[2::2]):
        plates[key] = value.strip()
        assert (work/f'plates/{key}.png').is_file()
assert len(plates) == 57
data = {'plates': plates}
for length, count, frames in [('180',148,5400),('20',39,607)]:
    long = length == '180'
    folder = root / f'yunnan/{length}s'
    guide = read(work/'guide.txt' if long else folder/'guide.txt')
    rows = [s.split('\t') for s in read((work if long else folder/'project')/'shots.tsv').splitlines()]
    if long:
        intro, body = guide.split('七　逐镜清单')
        notes = re.split(r'^\d{3}　\d\d:\d\d:\d\d ',body.split('八　实际提交')[0],flags=re.M)[1:]
        prefix = re.search('“(Create one cinematic.*)”', intro)[1]
        steps = re.split(r'^[一二三四五六]　',intro,flags=re.M)[1:]
    else:
        intro = guide.split('二、图像生成')[0]
        notes = re.split(r'^【\d\d  ',guide.split('四、用于剪辑')[0],flags=re.M)[1:]
        steps = re.split(r'^\d\d  ', intro,flags=re.M)[1:]
    assert len(rows) == len(notes) == count and len(steps) == (6 if long else 11)
    shots = []
    (site/length).mkdir(exist_ok=True)
    for i,(row,note) in enumerate(zip(rows,notes)):
        start,code,y,title,en = row[:5]
        plate = code if code in plates else code[:-1]
        cell = '单幅' if code == plate else '上中下'[int(code[-1])]+'格'
        assert plate in plates and title in note and (not long or plate+'.png' in note), (row,note[:120])
        item = dict(id=f'{i+1:03}', start=int(start), end=int(rows[i+1][0]) if i+1<count else frames,
                    title=title,en=en,area=row[8] if long else '',region=row[9] if long else '',plate=plate,
                    cell=cell,y=f'{float(y)*100:.1f}%')
        assert item['end'] > item['start'] and (i or item['start']==0)
        if long:
            desc,move = note.split('【画面描述】')[1].split('【运动和衔接】')
            prompt = desc.split('【在 A')[0].strip()
            item.update(prompt=(prefix+'\n\n' if cell!='单幅' else '')+prompt, motion=move.splitlines()[0].strip())
        else:
            before,after = note.split('\n后期动作\n')
            motion,check = after.split('\n目检\n')
            item.update(prompt=before.strip().split('\n\n')[-1].split('\n',1)[1].strip(),motion=motion.strip(),check=check.strip())
        assert item['prompt'] and item['motion']
        shots.append(item)
        name = item['id']+'.jpg'
        shutil.copyfile(folder/'stills'/name,site/length/name)
    data[length] = dict(shots=shots,steps=[s.strip().split('\n',1) for s in steps])
    print(length,len(shots),len(steps),frames)
assert len({x['area'] for x in data['180']['shots']}) == 146
(site/'film.js').write_text('const film = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n',encoding='utf8')
