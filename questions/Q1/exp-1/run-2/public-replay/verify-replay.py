"""Check a public replay against the preserved Run 2 artifacts without model calls."""
import csv, hashlib, json, math, re, statistics
from pathlib import Path
base = Path(__file__).resolve().parent
original = json.loads((base.parent / "results.json").read_text())
replay = json.loads((base / "results.json").read_text())
for k in ("model_revision", "seed", "locomo_sha256", "roster", "versions", "condition_order"):
    assert original[k] == replay[k], k
assert replay["done"] and replay["actual_arm_count"] == replay["planned_rows"] == 162
assert len(replay["writes"]) == 9 and all(w["status"] == "ok" for w in replay["writes"])
assert replay["chunk_parity_control"]["greedy_equal"]
assert replay["evaluator_sha256"] == "8e3be5d57ff2ff9ec5cd05939592f468c5f3f1fd95d13e431932bdf6bf0fd6fd"
assert hashlib.sha256((base.parent / "locked_cases.json").read_bytes()).hexdigest() == replay["run_2_roster_sha256"]
key = lambda a: (a["sample_id"], a["qa_index"], a["arm"])
old = {key(a): a for a in original["arms"]}
new = {key(a): a for a in replay["arms"]}
assert len(new) == len(replay["arms"]) == len(old) == 162 and new.keys() == old.keys()
with (base.parent / "case-scores.csv").open(newline="") as f:
    scores = {(a["sample_id"], int(a["qa_index"])): a for a in csv.DictReader(f)}
assert len(scores) == 54
for k, a in new.items():
    assert a["status"] == "ok"
    assert "prediction" not in a and "answer" not in a and "question" not in a
    assert a["response_sha256"] == hashlib.sha256(old[k]["prediction"].encode()).hexdigest()
    assert math.isclose(a["f1"], float(scores[k[:2]][k[2] + "_f1"]), abs_tol=1e-12)
    assert a["prompt_sha256"] == old[k]["prompt_sha256"]
for sid, i in scores:
    fresh, native, text = [new[sid, i, a] for a in ("fresh", "native", "text")]
    assert fresh["prompt_sha256"] == native["prompt_sha256"]
    assert fresh["input_tokens"] == native["input_tokens"]
    assert sum(text["prefill_chunk_lengths"]) == text["input_tokens"]
means = {}
for arm in ("fresh", "native", "text"):
    vals = [a["f1"] for a in new.values() if a["arm"] == arm]
    assert len(vals) == 54
    means[arm] = statistics.mean(vals)
    assert math.isclose(means[arm], replay["mean_f1"][arm], abs_tol=1e-12)
assert replay["positive_native_dialogues"] == 9
assert math.isclose(replay["native_minus_fresh"], means["native"] - means["fresh"], abs_tol=1e-12)
assert "formal batch recorded 162 complete True" in (base / "execution.log").read_text()
print("PASS 162/162 original response hashes, F1 values and prompt hashes; 54 matched questions, 9/9 writes:", means)
