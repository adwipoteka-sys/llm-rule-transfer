"""Independent local replication; never fills in missing results or merges hosted data."""
import csv, json, hashlib, pathlib, urllib.request, subprocess, datetime, random, os, time
ROOT=pathlib.Path(__file__).resolve().parent
SRC=ROOT/'ai_rule_transfer_pilot'
DATA=ROOT/'local_tasks_v2.csv'
RAW=ROOT/'local_raw.jsonl'
META=ROOT/'local_model_metadata.json'
MODELS=['qwen2.5:1.5b','llama3.2:1b','gemma3:1b','smollm2:1.7b-instruct-q5_0','granite3.3:2b','phi3.5:3.8b-mini-instruct-q5_0']
OPTIONS={'temperature':0,'seed':42,'num_ctx':2048,'num_predict':128}
PREFIX='Solve the problem. Return only the final answer. No tools.\n\n'
API='http://127.0.0.1:11434'
def call(path,data=None,timeout=180):
    payload=None if data is None else json.dumps(data).encode()
    request=urllib.request.Request(API+path,data=payload,headers={'Content-Type':'application/json'})
    return json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request,timeout=timeout))
def read(p):
    with p.open(newline='',encoding='utf8') as f: return list(csv.DictReader(f))
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write_json(p,data):
    tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2));tmp.replace(p)
def prepare():
    tasks=[r for r in read(SRC/'tasks.csv') if r['split']=='test']
    assert len(tasks)==60 and len({(r['id'],r['version']) for r in tasks})==60
    for r in tasks:
        # Resolve identified ambiguity before ANY local data are acquired.
        if r['id']=='arithmetic_base-04':
            v=r['version'];r['prompt']=r['prompt'].replace('10 + 9','A + 9').replace('numerals 10 and 9','numerals A and 9')
            # Decimal ten is denoted A, unambiguously, in both bases.
            assert int(r['expected_answer'],13 if v=='rule_changed' else 11)==19
        if r['family']=='letter_count':
            # Same intended word across all variants, with delimiters to exclude semantic ambiguity.
            words={'01':'circuit','02':'library','03':'equation','04':'velocity'}
            word=words[r['id'].rsplit('-',1)[1]]
            r['prompt']=r['prompt'].replace(word,'"'+word+'"')
            gold=sum(c in 'aeiou' for c in word) if r['version']=='rule_changed' else len(word)
            assert int(r['expected_answer'])==gold
    if DATA.exists():
        assert read(DATA)==tasks, 'Dataset changed since freeze'
    else:
        with DATA.open('w',newline='',encoding='utf8') as f:
            w=csv.DictWriter(f,fieldnames=list(tasks[0]));w.writeheader();w.writerows(tasks)
    return tasks
def rows():
    return [json.loads(l) for l in RAW.read_text().splitlines() if l.strip()] if RAW.exists() else []
def summary(tasks):
    seen=rows(); gold={(r['id'],r['version']):r['expected_answer'] for r in tasks}
    assert len(seen)==len({(r['model'],r['id'],r['version']) for r in seen})
    out={}
    for m in MODELS:
        subset=[r for r in seen if r['model']==m]
        out[m]={'observed':len(subset),'strict_correct':sum(r['answer'].strip().casefold()==gold[r['id'],r['version']].strip().casefold() for r in subset)}
    write_json(ROOT/'local_progress.json',{'time':utc(),'observed':len(seen),'planned':len(tasks)*len(MODELS),'strict_by_model':out,'dataset_sha256':hashlib.sha256(DATA.read_bytes()).hexdigest()})
    return out
def main():
    tasks=prepare(); data_hash=hashlib.sha256(DATA.read_bytes()).hexdigest()
    order=list(tasks);random.Random(20261226).shuffle(order)
    metadata=json.loads(META.read_text()) if META.exists() else {}
    summary(tasks)
    engine=call('/api/version')
    for m in MODELS:
        if len([r for r in rows() if r['model']==m])==60: continue
        tags=call('/api/tags')['models']
        if not any(r['name']==m for r in tags):
            print('DOWNLOADING',m,flush=True)
            subprocess.run(['ollama','pull',m],check=True)
            tags=call('/api/tags')['models']
        tag=next(r for r in tags if r['name']==m)
        assert not m.endswith(':cloud')
        show=call('/api/show',{'model':m})
        digest=tag['digest']
        if m in metadata and metadata[m]['digest']!=digest: raise RuntimeError('Model changed: '+m)
        metadata[m]={'digest':digest,'tag':tag,'show':show,'version':engine,'options':OPTIONS,'dataset_sha256':data_hash,'recorded_utc':utc()}
        write_json(META,metadata)
        seen={(r['model'],r['id'],r['version']) for r in rows()}
        remaining=[r for r in order if (m,r['id'],r['version']) not in seen]
        print('RUNNING',m,len(remaining),flush=True)
        for i,t in enumerate(remaining):
            # Each request is independent. Expected answer is never passed to model.
            payload={'model':m,'messages':[{'role':'user','content':PREFIX+t['prompt']}],'stream':False,'options':OPTIONS,'keep_alive':'90s' if i<len(remaining)-1 else 0}
            start=time.monotonic()
            response=call('/api/chat',payload,timeout=180)
            if response.get('done') is not True or response.get('error') or 'message' not in response: raise RuntimeError('Incomplete response')
            answer=response['message'].get('content')
            if not isinstance(answer,str): raise RuntimeError('Missing answer')
            result={'model':m,'digest':digest,'id':t['id'],'family':t['family'],'version':t['version'],'answer':answer,'time':utc(),'elapsed_seconds':round(time.monotonic()-start,3),'response':response}
            with RAW.open('a',encoding='utf8') as f:
                f.write(json.dumps(result,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
            s=summary(tasks)
            print(m,s[m]['observed'], '/60', t['id'],t['version'], 'done',flush=True)
    print('COMPLETE',summary(tasks),flush=True)
if __name__=='__main__':main()
