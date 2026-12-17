import json,glob,os,collections
B='D:/fps-slr/core-mix-2026-12-06/runner-f4-2026-12-16/full'
tot=0
for g in sorted(os.listdir(B)):
  for leg in ('armed','disarmed'):
    c=collections.Counter();odd=[]
    for p in glob.glob(f'{B}/{g}/{leg}/*/episodes.jsonl'):
      arm=p.replace('\\','/').split('/')[-2]
      rows=[json.loads(l) for l in open(p,encoding='utf-8')]
      for r in rows:
        s=r.get('steps');d=r.get('done_reason')
        c[(str(d),'full' if s==1000 else 'short' if s is not None else 'none')]+=1
        if s!=1000: odd.append((arm,r.get('group'),r.get('episode'),s,d))
      tot+=len(rows)
    print(g,leg,dict(c), odd if len(odd)<6 else len(odd))
print(tot)
