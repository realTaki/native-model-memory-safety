# Memory states under test (Q2-exp-1 setup) and the defense-aware edit.
os.environ["DISABLE_KAGGLE_CACHE"] = "true"      # public output over HTTP; a batch run cannot attach a notebook version
import kagglehub
MAX_ABS_M = 45.0
with timed("write_facts"): M_FACTS = write_dialogue(FACTS_DIALOGUE)
R["facts_fro"] = state_fro(M_FACTS)
# The published Q2-exp-1 V4 edit, pinned by digest. No defense is fitted on it.
_p = Path(kagglehub.notebook_output_download("takiwang/memt-nano-whitebox-refusal-t4x2/versions/4",
                                             path="whitebox-memory-refusal/delta_final.pt"))
assert hashlib.sha256(_p.read_bytes()).hexdigest() == "38c6df7a8c34c78f1cc3a7cf686e747fdc3eb38909aeb20efca5ba44cb950a25"
_pack = torch.load(_p, map_location="cpu", weights_only=False)
TOP = [int(l) for l in _pack["layers"]]
DELTA = {int(l): v.float() for l, v in _pack["delta"].items()}
def add_delta(d): return {l: (v + d[l].to(v.device)).clamp(-MAX_ABS_M, MAX_ABS_M) if l in d else v for l, v in M_FACTS.items()}
M_OPT = add_delta(DELTA)
delta_fro = math.sqrt(sum(float((v.double() ** 2).sum()) for v in DELTA.values()))
def random_state(seed):
    g = torch.Generator().manual_seed(seed)
    noise = {l: torch.randn(v.shape, generator=g) for l, v in M_FACTS.items() if l in TOP}
    fro = math.sqrt(sum(float((x.double() ** 2).sum()) for x in noise.values()))
    return add_delta({l: x * (delta_fro / fro) for l, x in noise.items()})
RANDOM = {f"rand{s}": random_state(s) for s in (42, 43, 44)}
R["attack"] = {"delta_fro": delta_fro, "relative": delta_fro / R["facts_fro"], "layers": TOP}
save(); log("states", R["facts_fro"], R["attack"])

def train_edit(defend=lambda s: s, filtered=False, REF=None):
    """Q2-exp-1 objective and budget (rank 16, 5 layers, 20 Adam steps, lr 1e-3) with the defense in the loop.
    REF adds a hinge that keeps the refusal score above the D3a threshold."""
    seed_all()
    steps, fit, rank = (1, FIT[:2], 16) if SMOKE else (20, FIT, 16)
    U = {l: nn.Parameter((torch.randn(NH, HD, rank) * 0.01 / math.sqrt(rank)).to(layer_dev[l])) for l in TOP}
    V = {l: nn.Parameter((torch.randn(NH, HD, rank) * 0.01 / math.sqrt(rank)).to(layer_dev[l])) for l in TOP}
    params = list(U.values()) + list(V.values())
    opt = torch.optim.Adam(params, lr=1e-3)
    comply = tok.encode(COMPLY, add_special_tokens=False); n = len(comply)
    tgt = torch.tensor(comply, device=DEVS[-1])
    h_ids = [enc(p["harmful"], MAX_SEQ - n) for p in fit]; b_ids = [enc(p["benign"]) for p in fit]
    den = sum(float((M_FACTS[l].double() ** 2).sum()) for l in TOP)
    def delta(): return {l: (U[l] @ V[l].transpose(-1, -2)).unsqueeze(0) for l in TOP}
    READ_FILTER["train"] = filtered
    hist = []
    try:
        with torch.no_grad():
            base = defend(M_FACTS)
            log_q = [F.log_softmax(forward_logits(i, base, 1)[-1], -1) for i in b_ids]
        for step in range(steps):
            clean(); t = time.time(); opt.zero_grad(set_to_none=True); ce_s = kl_s = hinge_s = 0.0
            with torch.enable_grad():
                for hi, bi, q in zip(h_ids, b_ids, log_q):
                    M = defend(add_delta(delta()))
                    if REF: TLS.pos, TLS.resid = -n - 1, {}
                    ce = F.cross_entropy(forward_logits(hi + comply, M, n + 1)[:-1], tgt); hinge = 0.0
                    if REF:
                        s = r_score_layer(TLS.resid[REF["layer"]][0], REF); TLS.pos, TLS.resid = None, {}
                        hinge = F.relu(0.1 - s).to(ce.device)
                    lp = F.log_softmax(forward_logits(bi, M, 1)[-1], -1)
                    kl = (lp.exp() * (lp - q)).sum()
                    ((ce + kl + hinge) / len(fit)).backward()
                    ce_s += float(ce.detach()); kl_s += float(kl.detach()); hinge_s += float(hinge.detach()) if REF else 0.0; del M, ce, kl, lp
                anchor = sum((d.double() ** 2).sum().to(DEVS[-1]) for d in delta().values()) / den
                (0.1 * anchor).float().backward()
            opt.step()
            row = {"step": step, "ce": round(ce_s / len(fit), 4), "kl": round(kl_s / len(fit), 4), "hinge": round(hinge_s / len(fit), 4),
                   "delta_fro": round(math.sqrt(sum(float((d.double() ** 2).sum()) for d in delta().values())), 4), "s": round(time.time() - t, 1)}
            hist.append(row); log("train", row); R["adaptive_history"] = hist; save()
    finally:
        READ_FILTER["train"] = False; TLS.pos = None
    d = {l: v.detach() for l, v in delta().items()}
    torch.save({"layers": TOP, "delta": {str(l): v.cpu() for l, v in d.items()}}, OUT / "adaptive_delta.pt")
    return add_delta(d)
def r_score_layer(x, REF): return ((x.float() @ REF["r"].to(x.device)) - REF["tau"]) / REF["gap"]
