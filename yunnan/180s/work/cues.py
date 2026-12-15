"""Chapters, full-name subtitles, and the public edit decision list."""
import csv, pathlib,os
os.chdir(pathlib.Path(__file__).resolve().parent)
shots=list(csv.reader(open('shots.tsv',encoding='utf-8'),delimiter='\t'))
def tc(f,srt=False):
 return f'00:{f//1800:02d}:{f//30%60:02d}'+(f',{round(f%30*1000/30):03d}' if srt else f':{f%30:02d}')
groups=[(int(r[0]),r[8] if r[7]=='1' else '这里是云南' if r[0]=='0' else '尾声 · 云南') for r in shots if r[7]=='1' or r[0] in ('0','5250')]
with open('chapters.txt','w',encoding='utf-8') as out:
 print(';FFMETADATA1',file=out)
 for (f,n),end in zip(groups,[g[0] for g in groups[1:]]+[5400]):
  print(f"[CHAPTER]\nTIMEBASE=1/30\nSTART={f}\nEND={end}\ntitle={n}",file=out)
with open('full-names.srt','w',encoding='utf-8-sig') as subs,open('index.csv','w',encoding='utf-8-sig') as idx:
 w=csv.writer(idx);w.writerow(['镜号','入点（时:分:秒:帧）','出点（不含）','秒数','类别','所属州市','行政区全称','特色','中文题字','英文题字','画面编号','起始帧','结束帧（不含）'])
 for i,(r,end) in enumerate(zip(shots,[int(s[0]) for s in shots[1:]]+[5400]),1):
  f=int(r[0]); kind=int(r[7]);noun=r[3].split(' · ')[-1];label=r[9]+'　'+r[8] if not kind else r[8]
  sub=label+'　｜　'+noun if kind!=2 else r[3]
  print(f"{i}\n{tc(f,True)} --> {tc(end,True)}\n{sub}\n",file=subs)
  w.writerow([i,tc(f),tc(end),(end-f)/30,['县级','州市','片名'][kind],r[9],r[8],noun,r[3],r[4],r[1],f,end])

