import json,re,os,datetime as dt
R=re.compile(r'(?<![\d/:])(\d{1,2})\s*[-.]?\s*(LEVEL UP|STREET CRED|HEADHUNTER|NETRUNNER|SHINOBI|SOLO|ENGINEER)\b',re.I)
ev=[]
for src,_,start in json.load(open('tl/sources.json')):
    p=f'tl/{src}/ocr_pop.txt'
    if not os.path.exists(p): continue
    for line in open(p,encoding='utf-8',errors='ignore'):
        if '\t' not in line: continue
        fn,txt=line.split('\t',1)
        if 'ROGUE' in txt.upper(): continue
        for m in R.finditer(txt):
            ev.append((start+int(fn[:6]),m.group(2).upper().replace('LEVEL UP','LEVEL'),int(m.group(1)),src,int(fn[:6])))
ev.sort()
out=[];last={}
for t,k,v,s,f in ev:
    if k in last and last[k][1]==v and t-last[k][0]<120: continue
    last[k]=(t,v)
    out.append(dict(clock=dt.datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M:%S'),stat=k,value=v,source=s,sec=f))
json.dump(out,open('tl/stat_timeline.json','w'),indent=1)
for e in out: print(e['clock'],e['stat'],e['value'],e['source'][-25:],e['sec'])
