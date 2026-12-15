"""Check the static language tables and the four stand-alone exports."""
import json
import re
from pathlib import Path

site=Path(__file__).resolve().parents[1]/'docs'
def read(file):
    return (site/file).read_text(encoding='utf8')

def load(file):
    return json.loads(read(file).split(' = ',1)[1].strip().rstrip(';'))

def numbers(s):
    return set(re.findall(r'(?<![a-zA-Z])\d+(?:\.\d+)?',re.sub(r'(?<=\d),(?=\d{3}\b)','',s)))

def chinese(s):
    return bool(re.search('[一-龥]',s))

def clean(s):
    return re.sub(r' +\n','\n',s)

f=load('film.js')
x=load('languages.js')
assert len(x['plates'])==57 and x['plates'].keys()==f['plates'].keys()
assert len(x['regions'])==19
for key,zh in x['plates'].items():
    assert chinese(zh) and len(zh)>45,key
    assert len(f['plates'][key])>400
    if len(f['plates'][key].splitlines())>=4:
        assert all(side+'格　' in zh for side in '上中下')
for v,n,steps in [('180',148,6),('20',39,11)]:
    original=f[v]['shots']
    local=x[v]['shots']
    assert len(original)==len(local)==n
    assert len(f[v]['steps'])==len(x[v]['steps'])==steps
    zh=read(f'guide-{v}-zh.txt')
    en=read(f'guide-{v}-en.txt')
    for (name,body),(title,translation) in zip(f[v]['steps'],x[v]['steps']):
        assert name in zh and title in en and chinese(body) and not chinese(translation)
        assert numbers(body)==numbers(translation),(name,numbers(body)^numbers(translation))
    for i,(s,t) in enumerate(zip(original,local),1):
        assert int(s['id'])==i
        assert s['title'] in zh and t['en'] in en
        assert s['motion'] in zh and t['motion'] in en and not chinese(t['motion'])
        assert s['motion'] and t['motion'] and s['en'] and t['en']
        z,e=(s,t) if v=='20' else (t,s)
        assert z['prompt'] in zh and chinese(z['prompt']) and len(z['prompt'])>25,(v,i)
        assert clean(e['prompt']) in en and len(e['prompt'])>60,(v,i)
        assert x['plates'][s['plate']] in zh and clean(f['plates'][s['plate']]) in en
        if v=='180':
            assert str(s['end']) in t['motion'] and t['area']
        else:
            assert s['check'] in zh and t['check'] in en and not chinese(t['check'])
            assert numbers(s['motion'])<=numbers(t['motion']),(i,s['motion'],t['motion'])
    for text in [zh,en]:
        assert len(re.findall(r'^\d{3}  ',text,re.M))==n
    assert not re.search('[A-Za-z ]{30}',zh)
    # Preserve the parenthetical species and instrument names in the English source.
    assert set(re.findall('[一-龥]+',en))<={'红嘴鸥','三弦','草果'}
    print(v,n,'shot pairs,',steps,'step pairs, both exports verified')
print('All 57 source prompt pairs verified.')
