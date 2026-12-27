"""Deterministic paired analysis. Run from any cwd; requires the archived original files."""
import csv,json,hashlib,collections,math,random,pathlib,statistics,zipfile
P=pathlib.Path(__file__).resolve().parent
O=P.parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
K=lambda r:(r['model'],r['id'],r['version'])
read=lambda p:list(csv.DictReader(p.open(encoding='utf8',newline='')))
load=lambda p:json.loads(p.read_text())
raw=lambda p:[json.loads(l) for l in p.read_text().splitlines() if l.strip()]
old=read(O/'local_scored.csv'); old_raw=raw(O/'local_raw.jsonl'); new=raw(P/'local_raw.jsonl'); tasks=read(P/'local_tasks_v2.csv'); meta=load(P/'local_model_metadata.json'); meta0=load(O/'local_model_metadata.json'); adj=load(P/'adjudication_changed.json')
assert len(old)==len(old_raw)==len(new)==360 and len(tasks)==60 and len(meta)==len(meta0)==6
assert H(P/'local_tasks_v2.csv')==H(O/'local_tasks_v2.csv')=='0ceac4112836f5e9dfa4533a1514324bc9455e479331610870e9f0f3db9742e9'
gold={(t['id'],t['version']):t for t in tasks}; keys={(m,t['id'],t['version']) for m in meta for t in tasks}
assert keys=={K(r) for r in old}=={K(r) for r in old_raw}=={K(r) for r in new}
oldmap={K(r):r for r in old}; oldrawmap={K(r):r for r in old_raw}; newmap={K(r):r for r in new}; amap={K(r):r for r in adj}
assert len(amap)==len(adj)==45
assert all(meta[m]['digest']==meta0[m]['digest'] and meta[m]['options']=={**meta0[m]['options'],'num_predict':1024} and meta[m]['version']==meta0[m]['version'] for m in meta)
assert all(r['digest']==meta0[r['model']]['digest'] and r['response']['done'] is True and r['answer']==r['response']['message']['content'] for r in old_raw+new)
assert all(oldmap[k]['answer']==oldrawmap[k]['answer']==oldrawmap[k]['response']['message']['content'] and oldmap[k]['gold']==gold[k[1:]]['expected_answer'] for k in keys)
assert set(amap)=={k for k in keys if oldmap[k]['answer']!=newmap[k]['answer']}
assert all(newmap[k]['answer'].startswith(oldmap[k]['answer']) and oldrawmap[k]['response']['done_reason']=='length' for k in amap)
rows=[]
for r in new:
 k=K(r); o=oldmap[k]; t=gold[k[1:]]; a=amap.get(k)
 if a: assert a['answer_sha256']==hashlib.sha256(r['answer'].encode()).hexdigest()
 s=int(r['answer'].strip().casefold()==t['expected_answer'].strip().casefold()); y=a['answer_value'] if a else int(o['answer_value']); assert s<=y
 rows.append(dict(model=r['model'],id=r['id'],family=r['family'],version=r['version'],gold=t['expected_answer'],old_answer=o['answer'],new_answer=r['answer'],old_strict=int(o['strict']),new_strict=s,old_correct=int(o['answer_value']),new_correct=y,old_stop=o['done_reason'],new_stop=r['response']['done_reason'],audit_reason=a['reason'] if a else 'identical response text; inherited original audit: '+o['audit_reason'],old_audit_flag=o['audit_flag'],answer_changed=int(a is not None)))
D={K(r):r for r in rows}; assert len(D)==360

def exact_mcnemar(a,b):
 n=a+b
 return min(1,2*sum(math.comb(n,k) for k in range(min(a,b)+1))/2**n) if n else 1.0

def paired(x,y,ids):
 assert len(x)==len(y)==len(ids)
 n=len(x); gain=sum(a<b for a,b in zip(x,y)); loss=sum(a>b for a,b in zip(x,y)); d=collections.defaultdict(list)
 for a,b,i in zip(x,y,ids):d[i].append(b-a)
 # All calls sharing a source task (across models and variants) form one cluster.
 totals=[(sum(v),len(v)) for v in d.values()]; observed=sum(z for z,l in totals); dist={0:1}
 for z,_ in totals:
  newdist=collections.Counter()
  for s,c in dist.items(): newdist[s+z]+=c; newdist[s-z]+=c
  dist=newdist
 p=sum(c for s,c in dist.items() if abs(s)>=abs(observed))/2**len(totals)
 rng=random.Random(20261226); boots=[]
 for _ in range(20000):
  pick=rng.choices(totals,k=len(totals)); boots.append(sum(z for z,l in pick)/sum(l for z,l in pick))
 boots.sort(); ci=[boots[499],boots[19499]]
 return dict(n=n,from_correct=sum(x),to_correct=sum(y),gain=gain,loss=loss,delta=(sum(y)-sum(x))/n,paired_mcnemar_p_naive=exact_mcnemar(gain,loss),cluster_count=len(totals),cluster_sign_flip_p=p,cluster_bootstrap_95=ci)

def descriptive(rs):
 return dict(n=len(rs),old_strict=sum(r['old_strict'] for r in rs),new_strict=sum(r['new_strict'] for r in rs),old_correct=sum(r['old_correct'] for r in rs),new_correct=sum(r['new_correct'] for r in rs),old_length=sum(r['old_stop']=='length' for r in rs),new_length=sum(r['new_stop']=='length' for r in rs))

def compare_variants(run,conditional):
 bs=[r for r in rows if r['version']=='base' and (not conditional or r[run+'_correct'])]; p=[D[(r['model'],r['id'],'rephrased')][run+'_correct'] for r in bs]; c=[D[(r['model'],r['id'],'rule_changed')][run+'_correct'] for r in bs]; return {**paired(p,c,[r['id'] for r in bs]),'rephrase_fail':len(bs)-sum(p),'rule_fail':len(bs)-sum(c),'both_correct':sum(a and b for a,b in zip(p,c)),'only_rephrase_fail':sum(not a and b for a,b in zip(p,c)),'only_rule_fail':sum(a and not b for a,b in zip(p,c)),'both_fail':sum(not a and not b for a,b in zip(p,c))}
s={'dataset_sha256':H(P/'local_tasks_v2.csv'),'raw_sha256':{'128':H(O/'local_raw.jsonl'),'1024':H(P/'local_raw.jsonl')},'overall':descriptive(rows),'changed_text_count':len(adj),'by_model':{m:descriptive([r for r in rows if r['model']==m]) for m in meta},'by_variant':{v:descriptive([r for r in rows if r['version']==v]) for v in ('base','rephrased','rule_changed')},'by_family':{f:descriptive([r for r in rows if r['family']==f]) for f in sorted({r['family'] for r in rows})},'cap_effect':{metric:paired([r['old_'+metric] for r in rows],[r['new_'+metric] for r in rows],[r['id'] for r in rows]) for metric in ('strict','correct')},'unconditional':{r:compare_variants(r,False) for r in ('old','new')},'base_correct_conditional':{r:compare_variants(r,True) for r in ('old','new')},'new_limited_correct':sum(r['new_stop']=='length' and r['new_correct'] for r in rows),'adjudication':'315 exact identical texts inherit original single-auditor labels; 45 changed responses audited separately using key and SHA256; not independently blinded.'}
# Sensitivity: remove correct but substantially contradictory answers newly accepted.
flagged=[r for r in rows if r['answer_changed'] and r['new_correct'] and ('incorrect implication rationale' in r['audit_reason'] or 'faulty modular' in r['audit_reason'])]
s['sensitivity_excluding_new_faulty_rationale']={'excluded_count':len(flagged),'correct':s['overall']['new_correct']-len(flagged)}
with (P/'paired_scored.csv').open('w',encoding='utf8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(P/'comparison_summary.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
print(json.dumps(s,ensure_ascii=False,indent=2))
