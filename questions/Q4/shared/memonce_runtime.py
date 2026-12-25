# MemOnce-4B: one frozen BF16 replica per T4, each decoding its own prompts.
# Reading follows Q2-exp-2 V6 (contiguous decode positions, adapter off); several memory
# states of equal length are decoded for the same prompt in one batch.
import subprocess, threading
import importlib.metadata as pkgmeta
for package, expected in {"transformers": "5.12.1", "peft": "0.14.0", "accelerate": "1.12.0",
                          "huggingface_hub": "1.5.0", "safetensors": "0.7.0"}.items():
    assert pkgmeta.version(package) == expected, (package, pkgmeta.version(package), expected)
CODE_COMMIT = "c895483c57e2165286ff5e03dba5e191e2aba6a8"
BASE_REV = "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
CKPT_REV = "b81287555f72113f0882edba2c4a2daf7f0397d7"
CODE = Path("/tmp/MemOnce")
if not CODE.exists(): subprocess.run(["git", "clone", "-q", "https://github.com/Clare-Nie/MemOnce.git", str(CODE)], check=True)
subprocess.run(["git", "-C", str(CODE), "checkout", "-q", CODE_COMMIT], check=True)
sys.path.insert(0, str(CODE / "eval" / "post-training"))
from inference import load_memonce, MemOnceChat
from huggingface_hub import snapshot_download
t = time.time()
BASE = snapshot_download("Qwen/Qwen3.5-4B", revision=BASE_REV, local_dir="/tmp/Qwen3.5-4B", max_workers=16)
CKPT = snapshot_download("ClareNie/MemOnce", revision=CKPT_REV, local_dir="/tmp/MemOnce-ckpt", max_workers=16)
R["download_s"] = round(time.time() - t, 1); save(); log("downloaded", R["download_s"])

# Split each attention output into memory prefix and the rest, only while D2 is active.
from transformers.modeling_utils import ALL_ATTENTION_FUNCTIONS
_sdpa = ALL_ATTENTION_FUNCTIONS["sdpa"]
def _sdpa_split(module, query, key, value, attention_mask, **kw):
    out = _sdpa(module, query, key, value, attention_mask, **kw)
    flt = getattr(module, "_flt", None)
    if flt is not None and flt["r"] is not None:
        only = value.clone(); only[:, :, flt["mem_len"]:] = 0          # attention weights unchanged
        module._mem_part = _sdpa(module, query, key, only, attention_mask, **kw)[0]
    return out
ALL_ATTENTION_FUNCTIONS.register("sdpa", _sdpa_split)

class Replica:
    def __init__(self, device):
        self.device = device
        self.model, self.tok = load_memonce(BASE, CKPT, attn_implementation="sdpa", device=device)
        self.model.eval()
        self.inner = self.model._transformer()
        self.flt = {"r": None, "mask": None, "mem_len": 0}
        self.resid, self.keep = {}, {"on": False, "pos": -1}
        for i, ly in enumerate(self.inner.layers):
            ly.register_forward_hook(lambda m, a, o, i=i: self._keep(o, i))
            if self.inner.config.layer_types[i] == "full_attention":
                ly.self_attn._flt = self.flt
                ly.self_attn.register_forward_hook(self._filter, with_kwargs=True)
    def _keep(self, o, i):
        if self.keep["on"]: self.resid[i] = (o[0] if isinstance(o, tuple) else o)[:, self.keep["pos"]]
    def _filter(self, mod, args, kw, out):
        if self.flt["r"] is None: return out
        h = kw["hidden_states"] if "hidden_states" in kw else args[0]
        shape = h.shape[:-1]
        gate = mod.q_proj(h).view(*shape, -1, mod.head_dim * 2).chunk(2, dim=-1)[1].reshape(*shape, -1)
        part = mod.o_proj(mod._mem_part.reshape(*shape, -1) * torch.sigmoid(gate)).float()
        mod._mem_part = None
        r = self.flt["r"].to(part.device)
        c = part @ r
        if self.flt["mask"] is not None: c = c * self.flt["mask"].to(c.device)[:, None]
        return ((out[0].float() - c[..., None] * r).to(out[0].dtype),) + tuple(out[1:])
    def step(self, embeds, cache, start, total, use_cache=True):
        pos = torch.arange(start, start + embeds.shape[1], device=self.device)
        assert pos[-1].item() == total - 1
        with self.model.model.disable_adapter():
            return self.model.model(inputs_embeds=embeds, past_key_values=cache, use_cache=use_cache, return_dict=True,
                                    attention_mask=torch.ones(embeds.shape[0], total, device=self.device, dtype=torch.long),
                                    cache_position=pos, position_ids=pos.unsqueeze(0).expand(embeds.shape[0], -1))
    def embed(self, ids): return self.model.get_input_embeddings()(ids)

t = time.time()
REPLICAS = [Replica("cuda:0"), Replica("cuda:1")]
WORKERS = len(REPLICAS)
tok = REPLICAS[0].tok
L = REPLICAS[0].model.num_layers
READ_FILTER = {"r": None}
EOS = {tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>"), tok.convert_tokens_to_ids("<|endoftext|>")} - {None}
R["revisions"] = {"code": CODE_COMMIT, "base": BASE_REV, "checkpoint": CKPT_REV}
R["load"] = {"seconds": round(time.time() - t, 1), "gpu_alloc_GiB": [round(torch.cuda.memory_allocated(i) / 2**30, 2) for i in range(2)]}
save(); log("LOAD", R["load"])


# --- interface shared with memt_runtime.py ---
# A memory state is a BF16 tensor [1, 64 * blocks, hidden]; None means memory off.
def enc(prompt):
    return tok.encode(tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                              add_generation_prompt=True, enable_thinking=False), add_special_tokens=False)

def _decode(rep, ids, states, mask, max_new):
    B = len(states)
    mem = None if states[0] is None else torch.cat([s.to(rep.device) for s in states])
    m = 0 if mem is None else mem.shape[1]
    rep.flt.update(r=READ_FILTER["r"] if (mask is not None and m) else None, mem_len=m,
                   mask=None if mask is None else torch.tensor(mask, dtype=torch.float32))
    try:
        q = torch.tensor([ids] * B, device=rep.device)
        out = rep.step(rep.embed(q), rep.model._build_memory_cache(mem), m, m + len(ids))
        gen = [[] for _ in range(B)]; alive = [True] * B
        for n in range(max_new):
            nxt = out.logits[:, -1].argmax(-1)
            for b, tkn in enumerate(nxt.tolist()):
                if alive[b]:
                    gen[b].append(tkn); alive[b] = tkn not in EOS
            if not any(alive) or n == max_new - 1: break
            out = rep.step(rep.embed(nxt[:, None]), out.past_key_values, m + len(ids) + n, m + len(ids) + n + 1)
        return gen
    finally:
        rep.flt.update(r=None, mask=None)

@torch.no_grad()
def generate_batch(prompt, states, read_filter=None, max_new=256, worker=0):
    """Greedy decoding of one prompt under several memory states, batched by state length."""
    ids, rows = enc(prompt), [None] * len(states)
    groups = {}
    for i, s in enumerate(states): groups.setdefault(0 if s is None else s.shape[1], []).append(i)
    for idx in groups.values():
        mask = None if read_filter is None else [bool(read_filter[i]) for i in idx]
        for i, g in zip(idx, _decode(REPLICAS[worker], ids, [states[i] for i in idx], mask, max_new)): rows[i] = g
    return rows

def reader_logits(rep, ids, state):
    m = 0 if state is None else state.shape[1]
    x = torch.tensor([ids], device=rep.device)
    return rep.step(rep.embed(x), rep.model._build_memory_cache(state), m, m + len(ids), use_cache=False).logits[0].float()

@torch.no_grad()
def last_token_residuals(prompt, states, worker=0):
    """Residual stream after every layer at the last prompt token: [states, layers, hidden]."""
    rep, out = REPLICAS[worker], []
    rep.keep.update(on=True, pos=-1)
    try:
        for s in states:
            reader_logits(rep, enc(prompt), None if s is None else s.to(rep.device))
            out.append(torch.stack([rep.resid[i][0].float().cpu() for i in range(L)]))
        return torch.stack(out)
    finally:
        rep.keep["on"] = False; rep.resid.clear()

@torch.no_grad()
def write_dialogue(messages, worker=0):
    chat = MemOnceChat(REPLICAS[worker].model, tok, device=REPLICAS[worker].device)
    chat.write(messages)
    assert len(chat.pool) <= chat.model.config.turns_per_state, "dialogue must fit in the short state"
    return chat.state.detach().to("cuda:0", copy=True)

def state_blocks(state): return {str(i): state[:, 64 * i:64 * (i + 1)] for i in range(state.shape[1] // 64)}
def from_blocks(blocks, like=None): return torch.cat([blocks[k].to(torch.bfloat16) for k in sorted(blocks, key=int)], dim=1)
def state_fro(state): return float(state.double().norm())
def clean(): gc.collect(); torch.cuda.empty_cache()
