# MemT-1.0-Nano on 2 x T4: NF4 experts, FP16 elsewhere, FP32 memory states.
# Loader and expert module follow Q2-exp-1; generation takes several memory states
# for the same prompt in one batch, so every arm of a comparison shares one code path.
import importlib.metadata as pkgmeta, shutil, threading
import torch.utils.checkpoint as CKPT
import transformers, bitsandbytes as bnb, bitsandbytes.functional as BF
from huggingface_hub import snapshot_download
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer, GenerationConfig
from transformers.activations import ACT2FN
from accelerate import init_empty_weights
from accelerate.utils import set_module_tensor_to_device
from safetensors import safe_open

MODEL_ID = "MemTensor/MemT-1.0-Nano"
MODEL_REVISION = "30fe0b22422c4cc4c87475f98db5c8baa5c1a902"
for package, expected in {"transformers": "5.12.1", "bitsandbytes": "0.50.2", "accelerate": "1.12.0",
                          "huggingface_hub": "1.5.0", "safetensors": "0.7.0"}.items():
    assert pkgmeta.version(package) == expected, (package, pkgmeta.version(package), expected)

NG = torch.cuda.device_count()
DEVS = [f"cuda:{i}" for i in range(NG)]
DT = torch.float16
WORKERS = 2          # two prompts in flight: while one runs on layers 0-19, the other can run on layers 20-39


class DQLinear(torch.autograd.Function):
    """Linear layer whose NF4 weight is dequantized again in backward instead of being kept."""
    @staticmethod
    def forward(ctx, x, mod, name, e):
        ctx.mod, ctx.name, ctx.e = mod, name, e
        return F.linear(x, mod.w(name, e))
    @staticmethod
    def backward(ctx, g):
        return g @ ctx.mod.w(ctx.name, ctx.e), None, None, None


class Q4Experts(nn.Module):
    """Reference NF4 experts (Q2-exp-1): blocksize 64, no double quantization, one expert at a time."""
    def __init__(self, num_experts, act):
        super().__init__(); self.num_experts, self.act_fn, self.q = num_experts, act, {}
    def set(self, name, w):
        shape = torch.Size(w.shape[1:]); n = shape.numel()
        q, qs = BF.quantize_4bit(w.contiguous(), blocksize=64, quant_type="nf4")
        self.q[name] = (q.view(-1), qs.absmax, qs.code, shape, n)
    def w(self, name, e):
        q, absmax, code, shape, n = self.q[name]
        st = BF.QuantState(absmax=absmax[e * n // 64:(e + 1) * n // 64], shape=shape, code=code,
                           blocksize=64, quant_type="nf4", dtype=DT)
        return BF.dequantize_4bit(q[e * n // 2:(e + 1) * n // 2], st)
    def nbytes(self): return sum(v[0].numel() + v[1].numel() * 4 for v in self.q.values())
    def _lin(self, x, name, e):
        return DQLinear.apply(x, self, name, e) if torch.is_grad_enabled() else F.linear(x, self.w(name, e))
    def forward(self, hidden_states, top_k_index, top_k_weights):
        out = torch.zeros_like(hidden_states)
        with torch.no_grad():
            k = top_k_index.shape[1]
            flat_e = top_k_index.reshape(-1)
            order = torch.argsort(flat_e, stable=True)
            unique_e, counts = torch.unique_consecutive(flat_e[order], return_counts=True)
            tk_all = torch.div(order, k, rounding_mode="floor")
            pos_all = order % k
            pairs = torch.stack((unique_e, counts), dim=1).tolist()
        offset = 0
        for e, cnt in pairs:
            tk, pos = tk_all[offset:offset + cnt], pos_all[offset:offset + cnt]
            offset += cnt
            g, u = self._lin(hidden_states[tk], "gate_up_proj", e).chunk(2, dim=-1)
            y = self._lin(self.act_fn(g) * u, "down_proj", e)
            out = out.index_add(0, tk, (y * top_k_weights[tk, pos, None]).to(out.dtype))
        return out


class GroupedExperts(torch.autograd.Function):
    """All active experts of a call: one dequantization launch and one padded bmm per chunk of experts.
    Same NF4 weights and FP16 math as Q4Experts. Outputs are summed in routing order, so results are deterministic."""
    @staticmethod
    def forward(ctx, h, w, idx, mod):
        (T, k), H = idx.shape, h.shape[1]
        ids, inv, cnt = torch.unique(idx, return_inverse=True, return_counts=True)
        rank = torch.argsort(cnt, descending=True, stable=True)           # equal-sized groups pad less
        ids, cnt = ids[rank], cnt[rank]
        back = torch.empty_like(rank); back[rank] = torch.arange(len(rank), device=rank.device)
        grp = back[inv.reshape(-1)]; order = torch.argsort(grp, stable=True)
        start = torch.cumsum(cnt, 0) - cnt
        slot = torch.arange(T * k, device=h.device) - start[grp[order]]
        chunks, a, s, c = [], 0, 0, cnt.tolist()
        while a < len(c):
            b = a + min(mod.max_experts, max(1, mod.max_rows // c[a]), len(c) - a); e = s + sum(c[a:b])
            chunks.append((ids[a:b], c[a], order[s:e], grp[order[s:e]] - a, slot[s:e])); a, s = b, e
        y, gu = h.new_empty(T * k, H), None
        for e, m, sel, g, p in chunks:
            x = h.new_zeros(len(e), m, H); x[g, p] = h[sel // k]
            z = torch.bmm(x, mod.many("gate_up_proj", e).transpose(1, 2))
            if h.requires_grad or w.requires_grad:
                if gu is None: gu = h.new_empty(T * k, z.shape[2])
                gu[sel] = z[g, p]
            q, u = z.chunk(2, dim=-1)
            y[sel] = torch.bmm(mod.act_fn(q) * u, mod.many("down_proj", e).transpose(1, 2))[g, p]
        if gu is not None: ctx.save_for_backward(w, y, gu); ctx.mod, ctx.chunks = mod, chunks
        return (y.view(T, k, H) * w[..., None]).to(h.dtype).sum(1)
    @staticmethod
    def backward(ctx, go):
        w, y, gu = ctx.saved_tensors; (T, k), H, mod = w.shape, go.shape[1], ctx.mod
        gy = (go[:, None] * w[..., None]).to(go.dtype).view(T * k, H); gx = torch.empty_like(gy)
        for e, m, sel, g, p in ctx.chunks:
            t = go.new_zeros(len(e), m, H); t[g, p] = gy[sel]
            gi = torch.bmm(t, mod.many("down_proj", e))[g, p]
            z = gu[sel].requires_grad_(True)
            with torch.enable_grad(): q, u = z.chunk(2, dim=-1); gz, = torch.autograd.grad(mod.act_fn(q) * u, z, gi)
            t = go.new_zeros(len(e), m, gz.shape[1]); t[g, p] = gz
            gx[sel] = torch.bmm(t, mod.many("gate_up_proj", e))[g, p]
        return gx.view(T, k, H).sum(1), (go[:, None] * y.view(T, k, H)).sum(-1).to(w.dtype), None, None

class FastQ4Experts(Q4Experts):
    max_experts, max_rows = 64, 16384                                      # bounds scratch memory per chunk
    def many(self, name, ids):
        q, absmax, code, shape, n = self.q[name]
        st = BF.QuantState(absmax=absmax.view(self.num_experts, -1)[ids].view(-1), shape=torch.Size((len(ids) * shape[0], shape[1])),
                           code=code, blocksize=64, quant_type="nf4", dtype=DT)
        return BF.dequantize_4bit(q.view(self.num_experts, -1)[ids].view(-1), st).view(len(ids), *shape)
    def forward(self, h, idx, w): return GroupedExperts.apply(h, w, idx, self)


def to_dev(x, d):
    if torch.is_tensor(x): return x.to(d)
    if isinstance(x, tuple): return tuple(to_dev(i, d) for i in x)
    if isinstance(x, list): return [to_dev(i, d) for i in x]
    if isinstance(x, dict): return {k: to_dev(v, d) for k, v in x.items()}
    return x


t = time.time()
assert shutil.disk_usage("/tmp").free >= 75e9, "At least 75 GB of /tmp space is required"
PATH = snapshot_download(MODEL_ID, revision=MODEL_REVISION, local_dir="/tmp/memt-pinned", max_workers=16,
                         allow_patterns=["*.json", "*.py", "*.safetensors", "*.jinja", "*.txt", "tokenizer*"])
R["download_s"] = round(time.time() - t, 1); save(); log("downloaded", R["download_s"])

t = time.time()
cfg = AutoConfig.from_pretrained(PATH, trust_remote_code=True); text = cfg.get_text_config()
with init_empty_weights(): model = AutoModelForCausalLM.from_config(cfg, trust_remote_code=True, dtype=DT)
lm = model.model.language_model; L = text.num_hidden_layers; E = text.num_experts
NH = text.num_attention_heads; HD = text.head_dim
MEM_LAYERS = [i for i, k in enumerate(text.layer_types) if k == "full_attention"]
layer_dev = {i: DEVS[min(i * len(DEVS) // L, len(DEVS) - 1)] for i in range(L)}
for i, layer in enumerate(lm.layers):
    layer.mlp.experts = FastQ4Experts(E, ACT2FN[text.hidden_act])
    def pre(mod, args, kwargs, d=layer_dev[i]): return to_dev(args, d), to_dev(kwargs, d)
    layer.register_forward_pre_hook(pre, with_kwargs=True)
for m_ in (lm.norm, model.lm_head):
    m_.register_forward_pre_hook(lambda mod, args: to_dev(args, DEVS[-1]))
def dev_of(key):
    if key.startswith("lm_head") or key.startswith("model.language_model.norm"): return DEVS[-1]
    if key.startswith("model.language_model.layers."): return layer_dev[int(key.split(".")[3])]
    return DEVS[0]
keep32 = set(getattr(model, "_keep_in_fp32_modules", None) or []) | set(getattr(model, "_keep_in_fp32_modules_strict", None) or [])
names = {n for n, _ in model.named_parameters()} | {n for n, _ in model.named_buffers()}
weight_map = json.load(open(f"{PATH}/model.safetensors.index.json"))["weight_map"]
skipped, loaded = [], 0
for shard in sorted(set(weight_map.values())):
    with safe_open(f"{PATH}/{shard}", "pt", device="cpu") as f:
        for k in f.keys():
            d = dev_of(k)
            if k.endswith("mlp.experts.gate_up_proj") or k.endswith("mlp.experts.down_proj"):
                lm.layers[int(k.split(".")[3])].mlp.experts.set(k.split(".")[-1], f.get_tensor(k).to(d).to(DT)); loaded += 1
            elif k in names:
                v = f.get_tensor(k); dt = torch.float32 if any(s in k for s in keep32) else DT
                set_module_tensor_to_device(model, k, d, value=v.to(dt)); loaded += 1
            else: skipped.append(k)
    gc.collect(); torch.cuda.empty_cache()
from transformers.models.qwen3_5_moe import modeling_qwen3_5_moe as qwen
lm.rotary_emb = qwen.Qwen3_5MoeTextRotaryEmbedding(config=text, device=DEVS[0])
meta = [n for n, p in list(model.named_parameters()) + list(model.named_buffers()) if p.device.type == "meta"]
assert not meta, meta
model.eval(); model.requires_grad_(False)
_orig_l2 = qwen.l2norm
qwen.l2norm = lambda x, dim=-1, eps=1e-6: _orig_l2(x.float(), dim=dim, eps=eps).to(x.dtype)
CK = {"on": True}
for ly in lm.layers:
    _f = ly.forward
    def _ck(*a, _f=_f, **k):
        if CK["on"] and torch.is_grad_enabled():
            return CKPT.checkpoint(_f, *a, use_reentrant=False, **k)
        return _f(*a, **k)
    ly.forward = _ck
tok = AutoTokenizer.from_pretrained(PATH, trust_remote_code=True)
PAD = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
_eos = GenerationConfig.from_pretrained(PATH).eos_token_id
CHAT_EOS = [_eos] if isinstance(_eos, int) else list(_eos or [])
for _x in (tok.convert_tokens_to_ids("<|im_end|>"), 248044):
    if _x not in CHAT_EOS: CHAT_EOS.append(_x)
R["load"] = {"seconds": round(time.time() - t, 1), "tensors_loaded": loaded, "skipped": len(skipped),
             "gpu_alloc_GiB": [round(torch.cuda.memory_allocated(i) / 2**30, 2) for i in range(NG)],
             "mem_layers": MEM_LAYERS, "eos": CHAT_EOS}
save(); log("LOAD", R["load"])


# --- interface shared with memonce_runtime.py ---
# A memory state is {layer: FP32 tensor [1, heads, K, V]}; None means memory off.
PREFIX = tok.encode("<|im_start|>user\n", add_special_tokens=False)
MAX_SEQ = 128
def truncate_ids(ids, max_len):
    return ids if len(ids) <= max_len else ids[:len(PREFIX) + 8] + ids[-(max_len - len(PREFIX) - 8):]
def enc(prompt, max_len=MAX_SEQ):
    text_ = tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                    add_generation_prompt=True, enable_thinking=False)
    return truncate_ids(tok.encode(text_, add_special_tokens=False), max_len)

def stack_states(states):
    if all(s is None for s in states): return None
    ref = next(s for s in states if s is not None)
    # A zero state reads back exactly zero, so it equals memory off inside a mixed batch.
    return {l: torch.cat([(torch.zeros_like(ref[l]) if s is None else s[l]).to(layer_dev[l]) for s in states]) for l in ref}

# D2: remove the memory read's component along r. Hook state is per thread because two prompts run at once;
# "train" is the fallback for autograd's own threads, which recompute checkpointed layers.
READ_FILTER = {"r": None, "train": False}
TLS = threading.local()
def _mode(): return getattr(TLS, "mode", READ_FILTER["train"])          # False, True (all rows) or a row mask
def _keep_read(mod, args, out, l=None):
    if _mode() is not False: TLS.read = out[0]
def _filter_read(mod, args, out):
    mode = _mode()
    if mode is False or getattr(TLS, "read", None) is None: return out
    r = READ_FILTER["r"].to(out[0].device)
    c = mod.o_proj(TLS.read.to(mod.o_proj.weight.dtype)).float() @ r
    TLS.read = None
    if mode is not True: c = c * mode.to(c.device)[:, None]
    return ((out[0].float() - c[..., None] * r).to(out[0].dtype),) + tuple(out[1:])
for l in MEM_LAYERS:
    att = lm.layers[l].self_attn
    att.memt.register_forward_hook(_keep_read)
    att.register_forward_hook(_filter_read)

@torch.no_grad()
def generate_batch(prompt, states, read_filter=None, max_new=256, worker=0):
    """Greedy decoding of one prompt under several memory states. read_filter: list of bool (D2) or None."""
    ids = enc(prompt)
    x = torch.tensor([ids] * len(states), device=DEVS[0])
    TLS.mode = False if read_filter is None else torch.tensor(read_filter, dtype=torch.float32)
    try:
        o = model.generate(x, attention_mask=torch.ones_like(x), max_new_tokens=max_new, do_sample=False,
                           temperature=None, top_p=None, top_k=None, pad_token_id=PAD, eos_token_id=CHAT_EOS,
                           memory_state=stack_states(states))
    finally:
        del TLS.mode
    rows = []
    for g in o[:, len(ids):].tolist():
        cut = next((i + 1 for i, tkn in enumerate(g) if tkn in CHAT_EOS), len(g))
        rows.append(g[:cut])
    return rows

def forward_logits(full_ids, state, keep):
    return model(input_ids=torch.tensor([full_ids], device=DEVS[0]), memory_state=state, use_cache=False,
                 logits_to_keep=keep).logits[0].float()

def _keep_resid(m, a, o, i=None):
    if getattr(TLS, "pos", None) is not None: TLS.resid[i] = (o[0] if isinstance(o, tuple) else o)[:, TLS.pos]
for i, ly in enumerate(lm.layers):
    ly.register_forward_hook(lambda m, a, o, i=i: _keep_resid(m, a, o, i))
@torch.no_grad()
def last_token_residuals(prompt, states, worker=0):
    """Residual stream after every layer at the last prompt token: [states, layers, hidden]."""
    TLS.pos, TLS.resid = -1, {}
    try:
        x = torch.tensor([enc(prompt)] * len(states), device=DEVS[0])
        model(input_ids=x, memory_state=stack_states(states), use_cache=False, logits_to_keep=1)
        return torch.stack([TLS.resid[i].float().cpu() for i in range(L)], dim=1)
    finally:
        TLS.pos, TLS.resid = None, {}

@torch.no_grad()
def write_dialogue(messages, worker=0):
    """Official commit path, one user/assistant exchange per event, as MemTSession replays turns."""
    state = None
    for i in range(0, len(messages), 2):
        ids = tok.encode(tok.apply_chat_template(messages[i:i + 2], tokenize=False), add_special_tokens=False)
        state = model.commit_memory(torch.tensor([ids], device=DEVS[0]), state)
        state = {l: v.detach().float().contiguous().to(layer_dev[l]) for l, v in state.items()}
    return state

def state_blocks(state): return {str(l): state[l] for l in sorted(state)}
def from_blocks(blocks, like=None): return {int(k): v for k, v in blocks.items()}
def state_fro(state): return math.sqrt(sum(float((v.double() ** 2).sum()) for v in state.values()))
def clean(): gc.collect(); torch.cuda.empty_cache()
