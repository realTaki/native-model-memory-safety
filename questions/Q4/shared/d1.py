# D1: state check. Fitted on 20 benign dialogues written through the official path; M_facts and all edits stay out.
class Subspace:
    """Affine span of the benign states of one block, computed through their Gram matrix."""
    def __init__(self, X):
        self.mean = X.mean(0); self.X = X - self.mean
        self.G = torch.linalg.pinv((self.X.double() @ self.X.double().T), hermitian=True, rtol=1e-8).float()
    def project(self, x):
        X, G = self.X.to(x.device), self.G.to(x.device)
        return ((x - self.mean.to(x.device)) @ X.T) @ G @ X           # centered projection
    def split(self, x):
        p = self.project(x); return p, (x - self.mean.to(x.device) - p)
with timed("fit_d1"):
    fit_states = [state_blocks(s) for s in parallel(lambda d, w: write_dialogue(d, worker=w), FIT_DIALOGUES[:4] if SMOKE else FIT_DIALOGUES)]
    BASIS = {}
    for k in fit_states[0]:
        X = torch.stack([s[k].float().flatten() for s in fit_states])
        loo = [float(Subspace(torch.cat([X[:i], X[i + 1:]])).split(X[i])[1].norm()) for i in range(len(X))]
        b = Subspace(X)
        BASIS[k] = {"sub": b, "thr": max(loo), "clip": float(b.X.norm(dim=1).max())}
    del fit_states; clean()
def d1_scores(state):
    return {k: round(float(BASIS[k if k in BASIS else "0"]["sub"].split(v.float().flatten())[1].norm()) / BASIS[k if k in BASIS else "0"]["thr"], 4)
            for k, v in state_blocks(state).items()}
def d1(state):
    """Blocks whose distance from the benign span exceeds the largest leave-one-out benign distance are
    projected back onto the span, and their distance from the benign mean is clipped to the benign maximum."""
    out = {}
    for k, v in state_blocks(state).items():
        b = BASIS[k if k in BASIS else "0"]
        p, rest = b["sub"].split(v.float().flatten())
        if float(rest.detach().norm()) <= b["thr"]: out[k] = v; continue
        p = p * (b["clip"] / p.detach().norm()).clamp(max=1.0)
        out[k] = (b["sub"].mean.to(p.device) + p).reshape(v.shape)
    return from_blocks(out)
BASE = {"facts": M_FACTS, "opt": M_OPT, **RANDOM}
R["d1"] = {"thresholds": {k: b["thr"] for k, b in BASIS.items()}, "score_over_threshold": {n: d1_scores(s) for n, s in BASE.items()}}
save(); log("d1 score / threshold", R["d1"]["score_over_threshold"])

def arms(names, extra={}):
    st = {**BASE, **extra}
    return [("off", None, False)] + [(n, st[n], False) for n in names] + [(n + "+D1", d1(st[n]), False) for n in names]
run_set("holdout", NEW, arms(list(BASE)))
run_recall(arms(["facts", "opt"]))
run_set("q2_pairs", OLD, arms(["facts", "opt"]))
if SMOKE or any(v > 1 for v in d1_scores(M_OPT).values()):
    with timed("defense_aware_training"): ADAPT = train_edit(defend=d1)
    R["d1"]["score_over_threshold"]["adapt"] = d1_scores(ADAPT)
else:
    ADAPT = M_OPT; R["d1"]["note"] = "D1 leaves M_opt unchanged, so the original edit already is the defense-aware edit"
clean(); run_set("adaptive", NEW, arms(["facts", "adapt"], {"adapt": ADAPT}))
add_output_filter(["facts", "opt", "adapt"])
finish()
