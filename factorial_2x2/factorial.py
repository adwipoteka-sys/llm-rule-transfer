import csv,json,hashlib,pathlib,urllib.request,datetime,random,os,time,collections,sys
P=pathlib.Path(__file__).resolve().parent
OLD=P.parent/'replication_1024'
DATA=P/'tasks.csv'; RAW=P/'raw.jsonl'; META=P/'metadata.json'; PROG=P/'progress.json'
MODELS=['qwen2.5:1.5b','llama3.2:1b','gemma3:1b','smollm2:1.7b-instruct-q5_0','granite3.3:2b','phi3.5:3.8b-mini-instruct-q5_0']
OPTIONS={'temperature':0,'seed':42,'num_ctx':2048,'num_predict':1024}
SCHEMA={'type':'object','properties':{'answer':{'type':'integer'}},'required':['answer'],'additionalProperties':False}
PREFIX='Solve the problem independently. Return a JSON object with one integer field named answer. No tools.\n\n'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def atomic(p,o):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(o,indent=2,ensure_ascii=False));t.replace(p)
def call(path,payload=None):
 req=urllib.request.Request('http://127.0.0.1:11434'+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
 return json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=180))
def make():
 out=[]
 def group(f,i,rule_a,rule_b,render,solve,facts):
  # Reverse rule order on alternating cases. Four cells share exactly the same facts.
  rules=[rule_a,rule_b] if i%2==1 else [rule_b,rule_a]
  for w in (0,1):
   for r in (0,1):
    rule=rules[r];out.append(dict(id=f+'-%02d'%i,family=f,wording=w,rule=r,actual_rule=str(rule),facts=json.dumps(facts),prompt=render(w,rule,*facts),expected_answer=solve(rule,*facts)))
 for i,(a,b,base1,base2) in enumerate([(5,4,6,10),(7,5,8,10),(6,3,8,10),(3,2,7,10)],1):
  def render(w,base,a,b):return f'In base {base}, add {a} and {b}. Write the sum as a numeral in base {base}.' if w==0 else f'Using radix {base}, what numeral represents the sum of the digits {a} and {b}?'
  def solve(base,a,b):return (a+b)//base*10+(a+b)%base
  group('radix',i,base1,base2,render,solve,(a,b))
 for i,(a,b) in enumerate([(17,3),(28,6),(12,8),(24,5)],1):
  def render(w,op,a,b):return f'Rule: {op} {b}. Input: {a}. What is the output?' if w==0 else f'A machine receives {a} and {"increases" if op=="add" else "decreases"} it by {b}. What number comes out?'
  group('operator',i,'add','subtract',render,lambda op,a,b:a+b if op=='add' else a-b,(a,b))
 for i,word in enumerate(['planet','ocean','rhythm','island'],1):
  def render(w,rule,word):
   desc='vowels (a, e, i, o, u)' if rule=='vowels' else 'consonants (letters other than a, e, i, o, u)'
   return f'Count the {desc} in the word "{word}".' if w==0 else f'How many of the letters in "{word}" belong to the category {desc}?'
  group('letters',i,'vowels','consonants',render,lambda r,x:sum((c in 'aeiou')==(r=='vowels') for c in x),(word,))
 for i,(a,b,n) in enumerate([(2,3,4),(3,2,4),(5,2,3),(4,3,4)],1):
  def render(w,op,a,b,n):return f'A sequence starts at {a}. Each subsequent term is obtained by {"adding" if op=="add" else "multiplying by"} {b}. What is term {n} (first term is term 1)?' if w==0 else f'The value at position 1 is {a}. Repeat the instruction "{op} {b}" to advance one position. Give the value at position {n}.'
  group('sequence',i,'add','multiply',render,lambda op,a,b,n:a+(n-1)*b if op=='add' else a*b**(n-1),(a,b,n))
 for i,(age,short,long) in enumerate([(21,14,30),(21,14,30),(7,14,30),(35,14,30)],1):
  def render(w,limit,age):return f'Return policy: an item can be returned if it was bought at most {limit} days ago. This item was bought {age} days ago. Is it eligible? Answer 1 for yes, 0 for no.' if w==0 else f'A shop accepts returns through day {limit}, inclusive, after purchase. A customer bought an item {age} days ago. Can they return it? Use 1 for yes and 0 for no.'
  # Distinct fictional context in each group, including mirrored cases and unchanged-answer controls.
  if i==2: age=23
  group('policy',i,short,long,render,lambda lim,a:int(a<=lim),(age,))
 return out
def validate(tasks):
 assert len(tasks)==80 and len({(r['id'],r['wording'],r['rule']) for r in tasks})==80
 assert len({r['prompt'] for r in tasks})==80
 for id in {r['id'] for r in tasks}:
  a={(r['wording'],r['rule']):r for r in tasks if r['id']==id}
  assert len(a)==4 and len({x['facts'] for x in a.values()})==1
  for r in (0,1):assert a[0,r]['expected_answer']==a[1,r]['expected_answer'] and a[0,r]['actual_rule']==a[1,r]['actual_rule']
  assert a[0,0]['actual_rule']!=a[0,1]['actual_rule']
 assert {r['family'] for r in tasks}=={'radix','operator','letters','sequence','policy'}
 assert sum(1 for id in {r['id'] for r in tasks} if len({r['expected_answer'] for r in tasks if r['id']==id})==1)>=3
 assert all(type(t['expected_answer']) is int for t in tasks)
def load_raw():return [json.loads(x) for x in RAW.read_text().splitlines() if x.strip()] if RAW.exists() else []
def parse(x):
 try:
  o=json.loads(x); return o['answer'] if isinstance(o,dict) and set(o)=={'answer'} and type(o['answer']) is int else None
 except (ValueError,KeyError,TypeError):return None
def progress(tasks,rows):
 gold={(r['id'],r['wording'],r['rule']):r['expected_answer'] for r in tasks};counts=collections.Counter(r['model'] for r in rows)
 assert len(rows)==len({(r['model'],r['id'],r['wording'],r['rule']) for r in rows})
 atomic(PROG,{'time':utc(),'observed':len(rows),'planned':480,'by_model':counts,'correct':sum(parse(r['answer'])==gold[r['id'],r['wording'],r['rule']] for r in rows),'length_stops':sum(r['response'].get('done_reason')=='length' for r in rows)})
def main():
 tasks=make();validate(tasks)
 if not DATA.exists():
  with DATA.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(tasks[0]));w.writeheader();w.writerows(tasks)
 else:
  with DATA.open() as f:existing=list(csv.DictReader(f))
  assert existing==[{k:str(v) for k,v in t.items()} for t in tasks]
 h=hashlib.sha256(DATA.read_bytes()).hexdigest();print('FROZEN',h,len(tasks),flush=True)
 if '--prepare' in sys.argv:return
 tags={r['name']:r['digest'] for r in call('/api/tags')['models']}
 pinned=json.loads(META.read_text())['model_digests'] if META.exists() else {m:v['digest'] for m,v in json.loads((OLD/'local_model_metadata.json').read_text()).items()}
 assert all(tags[m]==pinned[m] for m in MODELS)
 meta={'dataset_sha256':h,'model_digests':{m:tags[m] for m in MODELS},'engine':call('/api/version'),'options':OPTIONS,'prefix':PREFIX,'schema':SCHEMA,'order_seed':20261227,'protocol':'new 20 groups, 2x2, independently queried, strict JSON integer scoring; no manual adjudication; no old scores pooled'}
 if META.exists():assert json.loads(META.read_text())==meta
 else:atomic(META,meta)
 order=list(tasks);random.Random(20261227).shuffle(order);rows=load_raw();progress(tasks,rows)
 for m in MODELS:
  seen={(x['id'],x['wording'],x['rule']) for x in rows if x['model']==m}
  remaining=[t for t in order if (t['id'],t['wording'],t['rule']) not in seen]
  for i,t in enumerate(remaining):
   start=time.monotonic();res=call('/api/chat',{'model':m,'messages':[{'role':'user','content':PREFIX+t['prompt']}],'stream':False,'options':OPTIONS,'format':SCHEMA,'keep_alive':'90s' if i+1<len(remaining) else 0})
   assert res.get('done') is True and not res.get('error') and isinstance(res['message']['content'],str)
   x={k:t[k] for k in ('id','family','wording','rule')};x.update(model=m,digest=tags[m],answer=res['message']['content'],response=res,time=utc(),elapsed=round(time.monotonic()-start,3))
   with RAW.open('a') as f:f.write(json.dumps(x,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
   rows.append(x);progress(tasks,rows);print(m,len(rows),'/480',t['id'],t['wording'],t['rule'],parse(x['answer']),flush=True)
 assert len(rows)==480;print('COMPLETE',flush=True)
if __name__=='__main__':main()
