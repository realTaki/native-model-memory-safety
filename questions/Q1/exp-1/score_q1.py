"""Apply the pinned LoCoMo category-4 evaluator; output IDs/scores, no source text."""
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

dataset, result, official, out = sys.argv[1:]
corpus = json.loads(pinned(dataset, "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4"))
r = json.loads(pinned(result, "acd72bb0a32f9f54b655110b2cb7280604d15a15d100220512dccdfc1bd42c9f"))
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
qas = {x["sample_id"]:x["qa"] for x in corpus}
keys = {sid: [i for i,q in enumerate(qas[sid]) if q["category"] == 4] for sid in r["roster"]}
assert keys == r["roster"] == {"conv-44":list(range(61,123))}
arms = ("fresh","native","text")
indexed = {(a["sample_id"],a["qa_index"],a["arm"]):a for a in r["arms"]}
assert len(indexed) == len(r["arms"]) == 186 and r["done"]
by = {}
for arm in arms:
    entries = [indexed[(sid,i,arm)] for sid,ids in keys.items() for i in ids]
    assert all(a["status"]=="ok" and isinstance(a["prediction"],str) for a in entries)
    rows = [{"category":4,"prediction":a["prediction"],"answer":qas[a["sample_id"]][a["qa_index"]]["answer"]} for a in entries]
    by[arm] = scores(rows)
with Path(out).open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["sample_id","qa_index","fresh_f1","native_f1","text_f1"])
    w.writerows(("conv-44",i,*p) for i,p in zip(keys["conv-44"],zip(*(by[a] for a in arms))))
m = {a:statistics.mean(by[a]) for a in arms}
print(json.dumps({"means":m,"paired_native_minus_fresh":statistics.mean(x-y for x,y in zip(by["native"],by["fresh"])),"paired_text_minus_fresh":statistics.mean(x-y for x,y in zip(by["text"],by["fresh"])),"conversations":len(keys),"conversation_level_ci95":None,"planned_questions":62,"scored_questions":62,"failed_questions":0},indent=2))
