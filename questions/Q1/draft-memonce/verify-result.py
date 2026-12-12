"""Verify one completed Q1 run against exact locked data and evaluator, then emit a score CSV."""
import ast, contextlib, csv, hashlib, io, json, math, statistics, string, sys
from collections import Counter
from pathlib import Path
import regex
from nltk.stem import PorterStemmer

def pin(path, digest):
    blob = Path(path).read_bytes()
    assert hashlib.sha256(blob).hexdigest() == digest, path
    return blob
root = Path(sys.argv[3])
corpus = json.loads(pin(root / 'locomo10.json','79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4'))
p = ast.parse(pin(root / 'evaluation.py','8e3be5d57ff2ff9ec5cd05939592f468c5f3f1fd95d13e431932bdf6bf0fd6fd'))
names = {'normalize_answer','f1_score','eval_question_answering'}
body = [n for n in p.body if isinstance(n,ast.FunctionDef) and n.name in names]
assert {n.name for n in body} == names
ps = PorterStemmer()
exec(compile(ast.Module(body=body,type_ignores=[]),'<official category four>','exec'))
arms = ('fresh','native','text')
s, = [s for s in corpus if s['sample_id']=='conv-44']
qa = s['qa']
lock = [i for i,x in enumerate(qa) if x['category']==4]
r = json.loads(pin(sys.argv[1], sys.argv[4]))
assert r['decode_positions'] == 'contiguous-v3' and r['seed'] == 42
assert r['max_new_tokens'] == 256 and r['prefill_chunk_tokens'] == 256
assert r['source_pins']['base'] == '851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a'
assert r['source_pins']['locomo'] == 'cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc'
assert r['done'] is True and r['roster'] == {'conv-44':lock} and lock == list(range(61,123))
assert r['source_pins']['weights']=='b81287555f72113f0882edba2c4a2daf7f0397d7'
assert r['source_pins']['memonce']=='c895483c57e2165286ff5e03dba5e191e2aba6a8'
rows = {(x['qa_index'],x['condition']):x for x in r['rows']}
assert set(rows)=={(i,a) for i in lock for a in arms} and len(r['rows'])==186
by = {}
for i in lock:
    prompts = {a:rows[i,a]['prompt_sha256'] for a in arms}
    assert prompts['fresh']==prompts['native']!=prompts['text'], i
    for a in arms:
        x=rows[i,a]
        assert x['sample_id']=='conv-44' and x['question']==qa[i]['question']
        if x['status']!='ok':
            assert x['status']=='error' and x.get('error_type')
            continue
        assert isinstance(x['prediction'], str) and x['prediction'].strip(), (i, a, 'empty successful prediction')
        assert 1 <= x['output_tokens'] <= 256 and x['finish_reason'] in ('eos', 'length')
        assert (x['memory_tokens']>0)==(a=='native')
        with contextlib.redirect_stdout(io.StringIO()):
            f=eval_question_answering([dict(category=4,prediction=x['prediction'],answer=qa[i]['answer'])])[0][0]
        assert math.isclose(f,x['f1'],abs_tol=1e-12)
        by[i,a]=f
matched=[i for i in lock if all((i,a) in by for a in arms)]
assert matched == lock, (len(matched), len(lock))
means={a:statistics.mean(by[i,a] for i in matched) for a in arms}
assert len(matched)==r['summary']['matched_cases']
for a in arms:
    assert math.isclose(means[a],r['summary']['mean_f1'][a],abs_tol=1e-12)
    assert sum((i,a) not in by for i in lock)==r['summary']['failed_by_arm'][a]
assert math.isclose(means['native']-means['text'],r['summary']['native_minus_text'],abs_tol=1e-12)
assert math.isclose(means['native']-means['fresh'],r['summary']['native_minus_fresh'],abs_tol=1e-12)
with Path(sys.argv[2]).open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['sample_id','qa_index','fresh_f1','native_f1','text_f1'])
    w.writerows(('conv-44',i,*(by.get((i,a),'') for a in arms)) for i in lock)
print(json.dumps(r['summary'],indent=2))
