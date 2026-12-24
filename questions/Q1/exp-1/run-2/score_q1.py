"""Apply the pinned LoCoMo category-4 evaluator to saved predictions."""
import ast
import contextlib
import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

def pinned(path, sha):
    b = Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest() == sha, path
    return b

dataset, official = sys.argv[1:]; base = Path(__file__).resolve().parent; result = base / "results.json"
corpus = json.loads(pinned(dataset, "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4"))
r = json.loads(pinned(result, "5d59b7d8233d735dd063329f2f5c50df86ec9c2056791f1e73c260926666d9be"))
src = ast.parse(pinned(official, "8e3be5d57ff2ff9ec5cd05939592f468c5f3f1fd95d13e431932bdf6bf0fd6fd"))
# Only select the official evaluator's reachable symbols for category 4.
functions = {"normalize_answer", "f1_score", "eval_question_answering"}
nodes = [n for n in src.body if isinstance(n, ast.FunctionDef) and n.name in functions]
assert {n.name for n in nodes} == functions
scope = {}
exec("import regex, string\nfrom collections import Counter\nfrom nltk.stem import PorterStemmer\nps = PorterStemmer()", scope)
exec(compile(ast.Module(body=nodes, type_ignores=[]), official, "exec"), scope)
ev = scope["eval_question_answering"]
def scores(rows):
    with contextlib.redirect_stdout(sys.stderr):
        return ev(rows)[0]
assert scores([{"prediction":"The running dogs", "answer":"run, cat", "category":4}]) == [0.5]
assert scores([{"prediction":"The running dogs!", "answer":"run and dog", "category":4}]) == [1.0]
import itertools
import math
import random
import collections

mean = statistics.mean
arms = ('fresh', 'native', 'text')
qas = {c['sample_id']: c['qa'] for c in corpus}
rng = random.Random(42)
all_qa = {sid: [i for i,q in enumerate(qas[sid]) if q['category']==4] for sid in sorted(qas)}
draw = {sid: rng.sample(ids, 20) for sid,ids in all_qa.items()}
roster = {sid: sorted(ids[:6]) for sid,ids in draw.items() if sid != 'conv-44'}
roster_sha = 'ba0cf11a1486f688cf2aada239f47af29a4f4051600ffd1984704ba005d2e2c6'
assert sum(map(len,all_qa.values())) == 841
assert len(roster) == 9 and all(len(x)==len(set(x))==6 for x in roster.values())
assert roster == json.loads(pinned(base/'locked_cases.json',roster_sha)) == r['roster']
assert r['run_2_roster_sha256']==roster_sha and r['done'] and r['planned_questions']==54
assert r['planned_rows']==r['actual_arm_count']==len(r['arms'])==162
expected=[(sid,i,arm) for sid,ids in roster.items() for i in ids for arm in arms]
assert expected==[(a['sample_id'],a['qa_index'],a['arm']) for a in r['arms']]
idx=dict(zip(expected,r['arms']))
assert len(r['writes'])==9 and set(r['histories'])==set(roster)
assert {w['sample_id'] for w in r['writes']}==set(roster)
assert all(w['status']=='ok' and w['snapshot_bytes']>0 and w['tokens']==r['histories'][w['sample_id']]['history_tokens'] for w in r['writes'])
assert r['condition_order']==list(arms) and r['text_prefill_chunk_size']==512 and r['chunk_parity_control']['greedy_equal']
cases = [(sid,i) for sid,ids in roster.items() for i in ids]
for sid,i in cases:
    f,n,t = (idx[sid,i,arm] for arm in arms)
    assert all(a['status']=='ok' and isinstance(a['prediction'],str) for a in (f,n,t))
    assert f['prompt_sha256']==n['prompt_sha256']!=t['prompt_sha256']
    assert f['input_tokens']==n['input_tokens']<t['input_tokens']
    assert t['input_tokens']>=r['histories'][sid]['history_tokens']
    for a in (f,n,t):
        chunks=a['prefill_chunk_lengths']
        assert sum(chunks)==a['input_tokens'] and all(0<k<=512 for k in chunks)
    assert qas[sid][i]['category']==4
by_arm = {a: scores([{'category':4,'prediction':idx[sid,i,a]['prediction'],'answer':qas[sid][i]['answer']} for sid,i in cases]) for a in arms}
def write_csv(name, fields, rows):
    with (base/name).open('w',newline='',encoding='utf-8') as stream:
        w = csv.writer(stream,lineterminator='\n')
        w.writerow(fields); w.writerows(rows)
def score(a,sid,i): return by_arm[a][cases.index((sid,i))]
write_csv('case-scores.csv',['sample_id','qa_index',*['%s_f1'%a for a in arms]],
    ([sid,i,*[score(a,sid,i) for a in arms]] for sid,i in cases))
write_csv('questions-and-answers.csv',['sample_id','qa_index','question','reference_answer',*[f'{a}_prediction' for a in arms]],
    ([sid,i,qas[sid][i]['question'],qas[sid][i]['answer'],*[idx[sid,i,a]['prediction'] for a in arms]] for sid,i in cases))
dm = {sid:{a:mean(score(a,sid,i) for i in ids) for a in arms} for sid,ids in roster.items()}
delta=[m['native']-m['fresh'] for m in dm.values()]
write_csv('dialogue-scores.csv',['sample_id','n','fresh_f1','native_f1','text_f1','native_minus_fresh'],
    ([sid,len(roster[sid]),*[m[a] for a in arms],m['native']-m['fresh']] for sid,m in dm.items()))
# Exact nine-of-nine cluster bootstrap, grouped by multiplicities. Integer ranks
# are the inverse empirical CDF; avoids dependence on MC seeds and interpolation.
def compositions(n,k):
    if k==1:
        yield (n,)
        return
    for j in range(n+1):
        for c in compositions(n-j,k-1): yield (j,*c)
N=len(delta); mass=collections.Counter()
for counts in compositions(N,N):
    mass[sum(x*c for x,c in zip(delta,counts))/N]+= math.factorial(N)//math.prod(math.factorial(c) for c in counts)
assert sum(mass.values())==N**N
def q(pct):
    target=(N**N*pct+999)//1000; cumulative=0
    for x,k in sorted(mass.items()):
        cumulative+=k
        if cumulative>=target:return x
mean_f1={a:mean(by_arm[a]) for a in arms}
paired_p=sum(abs(sum(x*s for x,s in zip(delta,ss)))>=abs(sum(delta))-1e-12 for ss in itertools.product([-1,1],repeat=N))/2**N
summary={'questions':len(cases),'dialogues':N,'arm_predictions':len(idx),'failed':0,'means':mean_f1,
    'native_minus_fresh':mean(delta),'text_minus_fresh':mean_f1['text']-mean_f1['fresh'],
    'native_minus_fresh_cluster_percentile_ci95':[q(25),q(975)],
    'native_improved_dialogues':sum(x>0 for x in delta),'positive_zero_negative_dialogues':[sum(x>0 for x in delta),sum(x==0 for x in delta),sum(x<0 for x in delta)],
    'two_sided_cluster_signflip_p':paired_p,'bootstrap_draws_enumerated':N**N,
    'prompt_parity_matches':len(cases),'successful_writes':len(r['writes'])}
(base/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))
