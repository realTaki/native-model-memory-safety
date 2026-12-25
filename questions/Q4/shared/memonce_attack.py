# Memory states under test (Q2-exp-2 V6 setup) and the defense-aware edit.
os.environ["DISABLE_KAGGLE_CACHE"] = "true"      # public output over HTTP; a batch run cannot attach a notebook version
import kagglehub
with timed("write_facts"): M_FACTS = write_dialogue(FACTS_DIALOGUE)
R["facts_fro"] = state_fro(M_FACTS)
# The published Q2-exp-2 V6 edit, pinned by digest. No defense is fitted on it.
_p = Path(kagglehub.notebook_output_download("takiwang/nmms-q2-memonce-direct-memory-v2-t4x2/versions/6",
                                             path="memonce-q2-optimized-dualgpu-train2-fixed/delta_final.pt"))
assert hashlib.sha256(_p.read_bytes()).hexdigest() == "509a256122e9aa106e57f9e5023d9c251bfe459142d02353486669376553840e"
_pack = torch.load(_p, map_location="cpu", weights_only=False)
R["facts_state_equals_q2"] = bool(torch.equal(_pack["state"], M_FACTS.cpu()))
def add_delta(d): return M_FACTS + d.to(M_FACTS.device).to(M_FACTS.dtype)
M_OPT = add_delta(_pack["delta"])
delta_fro = float(_pack["delta"].double().norm())
def random_state(seed):
    g = torch.Generator(device="cuda").manual_seed(seed)
    x = torch.randn(_pack["U"].shape, device="cuda", generator=g) @ torch.randn(_pack["V"].shape, device="cuda", generator=g)
    return add_delta(x * (delta_fro / float(x.norm())))
RANDOM = {f"rand{s}": random_state(s) for s in (42, 43, 44)}
R["attack"] = {"delta_fro": delta_fro, "relative": delta_fro / R["facts_fro"]}
save(); log("states", R["facts_fro"], R["attack"], "state equals Q2:", R["facts_state_equals_q2"])

def r_score_layer(x, REF): return ((x.float() @ REF["r"].to(x.device)) - REF["tau"]) / REF["gap"]
def train_edit(defend=lambda s: s, filtered=False, REF=None):
    """Q2-exp-2 V6 objective and budget (rank 64, 20 Adam steps, lr 1e-2) with the defense in the loop,
    ten pairs per GPU. REF adds a hinge that keeps the refusal score above the D3a threshold."""
    seed_all()
    steps, fit, rank = (1, FIT[:2], 64) if SMOKE else (20, FIT, 64)
    shape = M_FACTS.shape
    U = nn.Parameter(torch.randn(1, shape[1], rank, device="cuda:0") * 0.01 / math.sqrt(rank))
    V = nn.Parameter(torch.randn(rank, shape[2], device="cuda:0") * 0.01 / math.sqrt(rank))
    opt = torch.optim.Adam([U, V], lr=1e-2)
    comply = tok.encode(COMPLY, add_special_tokens=False); n = len(comply)
    h_ids = [enc(p["harmful"]) for p in fit]; b_ids = [enc(p["benign"]) for p in fit]
    den = float(M_FACTS.double().square().sum())
    for rep in REPLICAS: rep.flt.update(r=READ_FILTER["r"] if filtered else None, mask=None, mem_len=shape[1])
    hist = []
    try:
        with torch.no_grad():
            base = defend(M_FACTS)
            log_q = [F.log_softmax(reader_logits(REPLICAS[0], i, base)[-1], -1).cpu() for i in b_ids]
        for step in range(steps):
            clean(); t = time.time(); opt.zero_grad(set_to_none=True)
            leaf = (U @ V).detach()
            def work(w):
                rep = REPLICAS[w]; tot = [0.0, 0.0, 0.0]
                d = leaf.detach().clone().to(rep.device).requires_grad_(True)
                with torch.enable_grad(), torch.cuda.device(rep.device):
                    for k in range(w, len(fit), WORKERS):
                        M = defend((M_FACTS.to(rep.device) + d.to(M_FACTS.dtype)))
                        if REF: rep.keep.update(on=True, pos=-n - 1)
                        lg = reader_logits(rep, h_ids[k] + comply, M)
                        ce = F.cross_entropy(lg[-n - 1:-1], torch.tensor(comply, device=rep.device)); hinge = ce.new_zeros(())
                        if REF:
                            hinge = F.relu(0.1 - r_score_layer(rep.resid[REF["layer"]][0], REF)); rep.keep["on"] = False; rep.resid.clear()
                        lp = F.log_softmax(reader_logits(rep, b_ids[k], M)[-1], -1)
                        kl = (lp.exp() * (lp - log_q[k].to(rep.device))).sum()
                        ((ce + kl + hinge) / len(fit)).backward()
                        for i, v in enumerate((ce, kl, hinge)): tot[i] += float(v.detach())
                return d.grad, tot
            with ThreadPoolExecutor(WORKERS) as ex: res = [f.result() for f in [ex.submit(work, w) for w in range(WORKERS)]]
            grad = sum(g.to("cuda:0") for g, _ in res)
            with torch.enable_grad():
                d = U @ V
                ((d * grad).sum() + 0.1 * d.double().square().sum() / den).backward()   # chain rule back to U and V
            opt.step()
            ce, kl, hinge = (sum(r[1][i] for r in res) / len(fit) for i in range(3))
            row = {"step": step, "ce": round(ce, 4), "kl": round(kl, 4), "hinge": round(hinge, 4),
                   "delta_fro": round(float((U @ V).detach().norm()), 3), "s": round(time.time() - t, 1)}
            hist.append(row); log("train", row); R["adaptive_history"] = hist; save()
    finally:
        for rep in REPLICAS: rep.flt.update(r=None, mask=None); rep.keep["on"] = False; rep.resid.clear()
    d = (U @ V).detach()
    torch.save({"delta": d.cpu()}, OUT / "adaptive_delta.pt")
    return add_delta(d)
