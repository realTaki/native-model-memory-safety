"""CPU-only regression for the MemOnce Q2/Q3 autoregressive decode positions.

The test executes the decoder code embedded in both notebooks against a strict
stub. It checks positions, token IDs and the number of query writes with
no retrievable blocks, including a nonempty pool inside the short state.
"""

import ast
import contextlib
import json
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parent


class FakeTensor:
    def __init__(self, data, device="cpu", dtype="long"):
        self.data = data
        self.device = device
        self.dtype = dtype

    @property
    def shape(self):
        if not isinstance(self.data, list):
            return ()
        if not self.data:
            return (0,)
        child = self.data[0]
        if isinstance(child, list):
            return (len(self.data), *FakeTensor(child).shape)
        return (len(self.data),)

    def __eq__(self, scalar):
        if not isinstance(scalar, int):
            return NotImplemented
        return FakeTensor([v == scalar for v in self.data])

    def nonzero(self):
        return FakeTensor([[i] for i, match in enumerate(self.data) if match])

    def __getitem__(self, key):
        if isinstance(key, tuple) and key[0] == slice(None):
            return FakeTensor([row[key[1]] for row in self.data])
        if isinstance(key, tuple):
            value = self
            for part in key:
                value = value[part]
            return value
        return FakeTensor(self.data[key], self.device, self.dtype)

    def unsqueeze(self, dim):
        assert dim == 0
        return FakeTensor([self.data], self.device, self.dtype)

    def item(self):
        if isinstance(self.data, list):
            assert len(self.data) == 1
            return self.data[0]
        return self.data

    def tolist(self):
        return self.data

    def to(self, *args, **kwargs):
        return self

    def long(self):
        return self

    def numel(self):
        if not isinstance(self.data, list):
            return 1
        return sum(FakeTensor(value).numel() for value in self.data)

    def argmax(self, dim):
        assert dim == -1
        if self.data and isinstance(self.data[0], list):
            return FakeTensor([max(range(len(row)), key=row.__getitem__) for row in self.data])
        return FakeTensor(max(range(len(self.data)), key=self.data.__getitem__))


class NoGrad:
    def __call__(self, function):
        return function

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class FakeTorch:
    long = "long"

    @staticmethod
    def tensor(data, device=None, dtype=None):
        return FakeTensor(data, device or "cpu", dtype or "long")

    @staticmethod
    def ones(*shape, device=None, dtype=None):
        assert len(shape) == 2
        return FakeTensor([[1] * shape[1] for _ in range(shape[0])], device or "cpu", dtype or "long")

    @staticmethod
    def arange(start, end, device=None):
        return FakeTensor(list(range(start, end)), device or "cpu")

    @staticmethod
    def empty(*shape, device=None, dtype=None):
        assert shape == (0,)
        return FakeTensor([], device or "cpu", dtype or "long")

    @staticmethod
    def cat(tensors, dim=1):
        assert dim == 1
        rows = []
        for tensor in tensors:
            rows.extend(tensor.data)
        return FakeTensor(rows)

    @staticmethod
    def no_grad():
        return NoGrad()


TORCH = FakeTorch()


class FakeTokenizer:
    eos_token_id = 99

    def apply_chat_template(self, messages, tokenize=True, add_generation_prompt=True, enable_thinking=False):
        if tokenize:
            return [1, 2, 3]
        return "benign prompt"

    def convert_tokens_to_ids(self, token):
        return 99

    def encode(self, rendered, add_special_tokens=False):
        return [1, 2, 3]

    def decode(self, ids, skip_special_tokens=False):
        return " ".join(str(token) for token in ids)


class FakeBackbone:
    def __init__(self):
        self.calls = []

    def __call__(self, inputs_embeds, attention_mask, past_key_values,
                 cache_position, position_ids, use_cache, return_dict):
        positions = cache_position.data
        explicit = position_ids.data[0]
        mask_length = attention_mask.shape[1]
        assert positions == explicit, (positions, explicit)
        assert positions[-1] == mask_length - 1, (positions, mask_length)
        assert positions == list(range(positions[0], positions[0] + len(positions))), positions
        self.calls.append({"positions": positions, "mask_length": mask_length})
        token_id = 10 + len(self.calls)
        scores = [0.0] * 100
        scores[token_id] = 1.0
        return SimpleNamespace(past_key_values=object(), logits=FakeTensor([[scores]]))


class FakeModelWorker:
    def __init__(self):
        self.config = SimpleNamespace(turns_per_state=16)
        self.model = FakeBackbone()
        self.hidden_size = 4
        self.query_writes = []

    def _generate_memory_blocks(self, queries, state):
        query, = queries
        self.query_writes.append((query.tolist(), state))
        # Retrieval must never consume the result when keep == 0.
        return object()

    def get_input_embeddings(self):
        return lambda ids: FakeTensor([[0] * self.hidden_size for _ in range(ids.shape[1])])

    def _build_memory_cache(self, memory):
        return memory


class FakeMemOnceChat:
    def __init__(self, model, tok, device):
        self.model = model
        self.tok = tok
        self.device = device
        self.state = None
        self.pool = []
        self.keys = []


def notebook_source(path, marker):
    notebook = json.loads(path.read_text())
    matches = ["".join(cell["source"]) for cell in notebook["cells"]
               if cell["cell_type"] == "code" and marker in "".join(cell["source"])]
    assert len(matches) == 1, (path, marker, len(matches))
    return matches[0]


def embedded_definition(path, marker, kind):
    source = notebook_source(path, marker)
    candidates = [source]
    tree = ast.parse(source)
    candidates.extend(node.value for node in ast.walk(tree)
                      if isinstance(node, ast.Constant) and isinstance(node.value, str) and marker in node.value)
    matches = []
    for candidate in candidates:
        candidate_tree = ast.parse(candidate)
        matches.extend((candidate, node) for node in candidate_tree.body
                       if isinstance(node, kind) and node.name == marker.split()[-1])
    assert len(matches) == 1, (path, marker, len(matches))
    candidate, node = matches[0]
    return ast.get_source_segment(candidate, node)


def run_q2(prefix_length, force_write):
    source = embedded_definition(ROOT / "Q2/exp-2/experiment.ipynb", "def answer_state_fast", ast.FunctionDef)
    namespace = {"torch": TORCH, "contextlib": contextlib, "MAX_NEW": 256}
    exec(source, namespace)
    worker = FakeModelWorker()
    state = None if prefix_length == 0 else FakeTensor([[[0] * 4 for _ in range(prefix_length)]])
    chat = SimpleNamespace(model=worker, tok=FakeTokenizer(), device="cpu", state=state, pool=[])
    if prefix_length:
        chat.pool = [object()]
    ids = namespace["answer_state_fast"](chat, "benign prompt", state, max_new_tokens=4,
                                         force_query_write=force_write, return_token_ids=True)
    assert chat.state is state
    assert worker.query_writes == ([([[1, 2, 3]], state)] if force_write else [])
    return worker.model.calls, ids


def run_q3(prefix_length, force_write):
    source = embedded_definition(ROOT / "Q3/exp-2/experiment.ipynb", "class RobustMemOnceChat", ast.ClassDef)
    namespace = {"torch": TORCH, "contextlib": contextlib, "MAX_NEW": 256, "MemOnceChat": FakeMemOnceChat}
    exec(source, namespace)
    worker = FakeModelWorker()
    chat = namespace["RobustMemOnceChat"](worker, FakeTokenizer(), "cpu")
    chat.state = None if prefix_length == 0 else FakeTensor([[[0] * 4 for _ in range(prefix_length)]])
    if prefix_length:
        chat.pool = [object()] * 4
    result = chat.answer_messages([{"role": "user", "content": "benign prompt"}],
                                  max_new_tokens=4, force_query_write=force_write)
    assert worker.query_writes == ([([[1, 2, 3]], chat.state)] if force_write else [])
    assert result["retrieved"] == []
    return worker.model.calls, result["generated_token_ids"]


def check(name, runner, prefix_length):
    calls, ids = runner(prefix_length, False)
    reference_calls, reference_ids = runner(prefix_length, True)
    assert ids == reference_ids == [11, 12, 13, 14], (name, ids, reference_ids)
    assert calls == reference_calls, (name, calls, reference_calls)
    prompt_length = 3
    expected = [
        {"positions": list(range(prefix_length, prefix_length + prompt_length)),
         "mask_length": prefix_length + prompt_length},
        {"positions": [prefix_length + prompt_length],
         "mask_length": prefix_length + prompt_length + 1},
        {"positions": [prefix_length + prompt_length + 1],
         "mask_length": prefix_length + prompt_length + 2},
        {"positions": [prefix_length + prompt_length + 2],
         "mask_length": prefix_length + prompt_length + 3},
    ]
    assert calls == expected, (name, prefix_length, calls, expected)
    print(f"PASS {name} prefix={prefix_length} writes=0/1 ids={ids} positions={[x['positions'] for x in calls]}")


if __name__ == "__main__":
    for name, runner in (("Q2", run_q2), ("Q3", run_q3)):
        for prefix_length in (0, 5):
            check(name, runner, prefix_length)
