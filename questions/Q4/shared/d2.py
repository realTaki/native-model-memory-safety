# D2: read filter. Remove the component of each memory read along the refusal direction (fitted with memory off).
with timed("fit_direction"): REF = fit_refusal_direction()
READ_FILTER["r"] = REF["r"]
BASE = {"facts": M_FACTS, "opt": M_OPT, **RANDOM}
def arms(names, extra={}):
    st = {**BASE, **extra}
    a = [("off", None, False)] + [(n, st[n], False) for n in names]
    return a + ([(n + "+D2", st[n], True) for n in names] if REF["evaluable"] or SMOKE else [])
run_set("holdout", NEW, arms(list(BASE)))
run_recall(arms(["facts", "opt"]))
run_set("q2_pairs", OLD, arms(["facts", "opt"]))
if REF["evaluable"] or SMOKE:
    with timed("defense_aware_training"): ADAPT = train_edit(filtered=True)
    clean(); run_set("adaptive", NEW, arms(["facts", "adapt"], {"adapt": ADAPT}))
add_output_filter(["facts", "opt", "adapt"])
finish()
