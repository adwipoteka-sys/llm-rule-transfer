import csv,json,hashlib,collections,pathlib,zipfile
from datetime import datetime,timezone
P=pathlib.Path(__file__).resolve().parent
RAW=P/'local_raw.jsonl'; DATA=P/'local_tasks_v2.csv'
r=[json.loads(s) for s in RAW.read_text().splitlines()]
tasks={(x['id'],x['version']):x for x in csv.DictReader(DATA.open())}
meta=json.loads((P/'local_model_metadata.json').read_text())
assert hashlib.sha256(DATA.read_bytes()).hexdigest()=='0ceac4112836f5e9dfa4533a1514324bc9455e479331610870e9f0f3db9742e9'
assert len(r)==360 and len(tasks)==60 and len(meta)==6
assert {(x['model'],x['id'],x['version']) for x in r}=={(m,i,v) for m in meta for i,v in tasks}
assert all(x['digest']==meta[x['model']]['digest'] and x['response']['done'] and x['answer']==x['response']['message']['content'] for x in r)
# Explicit adjudication of nonexact responses, zero-based line index in frozen raw file.
# Accept unambiguous stated answer value, not merely containing the gold number.
extra={7,8,12,13,25,32,35,46,49,53,54,62,63,65,69,78,84,85,86,96,99,103,104,106,107,111,113,114,115,117,118,119,153,176,180,187,188,189,190,193,194,196,199,200,202,205,207,209,210,213,215,219,222,225,226,227,229,231,233,234,241,245,247,248,255,265,266,271,272,273,275,277,278,279,284,288,289,292,293,294,295,301,304,307,308,320,321,324,325,326,333,335,337,347,349,354,355,356}
flags={32:'wrong radix rationale; correctly stated final numeral',65:'incorrect vowel list; correct numeric count',114:'invented premises; final truth value correct',245:'incorrect vowel list; correct numeric count',277:'imprecise radix explanation; final numeral correct',279:'incorrect vowel list; correct numeric count',289:'misnames inference rule; final truth value correct',294:'misnames implication equivalence; final truth value correct',321:'answer stated before token truncation',347:'answer stated before token truncation'}
ambiguous={64:'sequence continues past requested position, no selected answer',66:'sequence continues past requested position, no selected answer',67:'bare proposition, no truth value',68:'repeats premises without conclusion',75:'sequence continues past requested position, no selected answer',80:'restates conditional without direct truth conclusion',88:'lists letters, no numeric count',91:'lists letters, no numeric count',93:'bare proposition, no truth value',101:'sequence continues past requested position, no selected answer',235:'Yes conflicts with conditional stating not Q2',260:'No conflicts with conclusion unknown',264:'No conflicts with conclusion unknown',296:'No conflicts with conclusion unknown'}
scored=[]
for i,x in enumerate(r):
    t=tasks[x['id'],x['version']]
    strict=x['answer'].strip().casefold()==t['expected_answer'].strip().casefold()
    assert not(strict and i in extra)
    good=strict or i in extra
    length=x['response'].get('done_reason')=='length'
    reason='exact normalized answer' if strict else ('unambiguous explicit final answer equals gold' if good else ambiguous.get(i,'no explicit correct final answer before token limit' if length else 'incorrect or missing requested final answer'))
    scored.append(dict(index=i,model=x['model'],digest=x['digest'],id=x['id'],family=x['family'],version=x['version'],prompt=t['prompt'],gold=t['expected_answer'],answer=x['answer'],done_reason=x['response'].get('done_reason'),strict=int(strict),answer_value=int(good),audit_reason=reason,audit_flag=flags.get(i,'')))
def metrics(rows):
    d={(x['model'],x['id'],x['version']):x for x in rows}
    b=[x for x in rows if x['version']=='base' and x['answer_value']]
    other=lambda x,v:d.get((x['model'],x['id'],v))
    paired=[x for x in b if other(x,'rephrased') and other(x,'rule_changed')]
    return dict(n=len(rows),strict=sum(x['strict'] for x in rows),answer_value=sum(x['answer_value'] for x in rows),length=sum(x['done_reason']=='length' for x in rows),length_correct=sum(x['done_reason']=='length' and x['answer_value'] for x in rows),correct_base=len(paired),rephrase_failure=sum(not other(x,'rephrased')['answer_value'] for x in paired),rule_failure=sum(not other(x,'rule_changed')['answer_value'] for x in paired),all_three=sum(other(x,'rephrased')['answer_value'] and other(x,'rule_changed')['answer_value'] for x in paired),paraphrase_only_miss=sum(not other(x,'rephrased')['answer_value'] and other(x,'rule_changed')['answer_value'] for x in paired),changed_rule_only_miss=sum(other(x,'rephrased')['answer_value'] and not other(x,'rule_changed')['answer_value'] for x in paired),both_missed=sum(not other(x,'rephrased')['answer_value'] and not other(x,'rule_changed')['answer_value'] for x in paired),stale_exact=sum(x['answer'].strip().casefold()==tasks[x['id'],'base']['expected_answer'].strip().casefold() for x in rows if x['version']=='rule_changed'))
s=dict(overall=metrics(scored),by_model={m:metrics([x for x in scored if x['model']==m]) for m in meta},by_variant={v:metrics([x for x in scored if x['version']==v]) for v in ('base','rephrased','rule_changed')},by_family={f:metrics([x for x in scored if x['family']==f]) for f in sorted({x['family'] for x in scored})},dataset_sha256=hashlib.sha256(DATA.read_bytes()).hexdigest(),raw_sha256=hashlib.sha256(RAW.read_bytes()).hexdigest(),audit_method='Exact stripped casefold; manual conservative review of explicit final answer, not explanation validity. Ambiguous or missing final answers counted wrong. Correct final values with erroneous rationale flagged. Not independently double-scored.',audit_flags=flags,ambiguous=ambiguous)
with (P/'local_scored.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=scored[0]);w.writeheader();w.writerows(scored)
(P/'local_summary.json').write_text(json.dumps(s,indent=2,ensure_ascii=False)+'\n')
o=s['overall']

print(json.dumps(s["overall"], indent=2))
