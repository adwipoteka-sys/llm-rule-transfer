import csv,json,collections,random,hashlib,itertools,math,zipfile,pathlib
import factorial as f
P=f.P
rows=f.load_raw();tasks=f.make();f.validate(tasks);meta=json.loads(f.META.read_text());assert len(rows)==480
assert hashlib.sha256(f.DATA.read_bytes()).hexdigest()==meta['dataset_sha256']
gold={(t['id'],t['wording'],t['rule']):t['expected_answer'] for t in tasks}
assert len({(r['model'],r['id'],r['wording'],r['rule']) for r in rows})==480
assert all(r['digest']==meta['model_digests'][r['model']] and r['response']['done'] and r['response']['message']['content']==r['answer'] for r in rows)
scored=[]
for r in rows:
 key=(r['id'],r['wording'],r['rule']);a=f.parse(r['answer']);scored.append({**{k:r[k] for k in ('model','id','family','wording','rule')},'parsed':a,'gold':gold[key],'correct':int(a==gold[key]),'unscorable':int(a is None),'length_stop':int(r['response'].get('done_reason')=='length'),'raw_answer':r['answer']})
with (P/'scored.csv').open('w',newline='') as o:w=csv.DictWriter(o,fieldnames=list(scored[0]));w.writeheader();w.writerows(scored)
keys=list(itertools.product((0,1),repeat=2));cells={}
for w,r in keys:
 zz=[s for s in scored if (s['wording'],s['rule'])==(w,r)];assert len(zz)==120;cells[f'{w}{r}']={'n':len(zz),'correct':sum(s['correct'] for s in zz),'unscorable':sum(s['unscorable'] for s in zz),'length':sum(s['length_stop'] for s in zz)}
ids=sorted({s['id'] for s in scored});by_id={}
for id in ids:
 z=[s for s in scored if s['id']==id];assert len(z)==24;by_id[id]={f'{w}{r}':sum(s['correct'] for s in z if (s['wording'],s['rule'])==(w,r))/6 for w,r in keys}
def contrasts(c):return ((c['10']+c['11']-c['00']-c['01'])/2,(c['01']+c['11']-c['00']-c['10'])/2,c['11']-c['10']-c['01']+c['00'])
vals=[contrasts(by_id[id]) for id in ids];labels=['wording_main','rule_main','interaction'];rng=random.Random(271226);boots=[[] for _ in labels]
# Stratify resampling by the five fixed families; resample whole task groups, paired across models and all cells.
families=collections.defaultdict(list)
for id,v in zip(ids,vals):families[id.rsplit('-',1)[0]].append(v)
for _ in range(20000):
 x=[v for g in families.values() for v in rng.choices(g,k=len(g))]
 for j in range(3):boots[j].append(sum(v[j] for v in x)/len(x))
effects={}
for j,n in enumerate(labels):
 v=sorted(boots[j]);effects[n]={'estimate_pp':100*sum(x[j] for x in vals)/len(vals),'bootstrap_95_pp':[100*v[499],100*v[19499]]}
# Full paired correctness patterns, including invariant-answer controls, not independent observations.
patterns=collections.Counter();controls=[];changed=[]
for m in f.MODELS:
 for id in ids:
  ss={(s['wording'],s['rule']):s for s in scored if s['model']==m and s['id']==id};patterns[''.join(str(ss[k]['correct']) for k in keys)]+=1
  (controls if gold[id,0,0]==gold[id,0,1] else changed).append(ss)
by_model={m:{f'{w}{r}':sum(s['correct'] for s in scored if s['model']==m and (s['wording'],s['rule'])==(w,r)) for w,r in keys} for m in f.MODELS}
by_family={n:{f'{w}{r}':sum(s['correct'] for s in scored if s['family']==n and (s['wording'],s['rule'])==(w,r)) for w,r in keys} for n in families}
summary={'n':480,'groups':20,'cells':cells,'effects':effects,'by_model':by_model,'by_family':by_family,'patterns':patterns,'invariant_groups':len(controls)//6,'changed_groups':len(changed)//6,'unscorable':sum(s['unscorable'] for s in scored),'length':sum(s['length_stop'] for s in scored),'total_correct':sum(s['correct'] for s in scored)}
f.atomic(P/'summary.json',summary)

print(json.dumps(summary, indent=2))
