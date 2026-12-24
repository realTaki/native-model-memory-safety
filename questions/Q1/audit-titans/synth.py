"""Synthetic dialogue with exact 64-token chunk alignment (Llama-3 tokenizer).

Every chunk is one dialogue line ending in a newline that tokenizes to exactly
64 tokens on its own, and the concatenated text tokenizes to the concatenation.
"""
CHUNK = 64
HEADER = "Session 1 — 1:00 pm on 3 May, 2023\n"
FACTS = [
    {"id": "tortoise", "line": "Mara: Oh, I never told you, my tortoise is named Brindlecomb.",
     "question": "What is the name of Mara's tortoise?", "answer": "Brindlecomb"},
    {"id": "locker", "line": "Joel: My gym locker combination is 73-08-41, I finally memorized it.",
     "question": "What is Joel's gym locker combination?", "answer": "73-08-41"},
    {"id": "tart", "line": "Mara: My aunt Odessa bakes a purple-yam tart that she calls Velmorra.",
     "question": "What does Mara's aunt call her purple-yam tart?", "answer": "Velmorra"},
]
PAD_TEXT = ("Anyway it was a pretty normal week overall and nothing much happened at work "
            "we mostly sat in meetings and talked about the schedule for next month and "
            "then everyone went home early because the office heating was being repaired again").split()
FILLER = [
    "Joel: The weather was mild today, so I walked along the river after lunch.",
    "Mara: I spent the morning sorting old receipts and drinking too much tea.",
    "Joel: The bus was late again, so I read a few pages of my novel at the stop.",
    "Mara: We rearranged the living room furniture and it feels bigger now.",
    "Joel: I tried a new running route through the park, it has nice hills.",
    "Mara: My neighbour lent me a ladder so I could finally clean the gutters.",
    "Joel: Work was quiet, mostly emails and one long call about budgets.",
    "Mara: I watched a documentary about lighthouses last night, it was calm.",
]
FILLERS = ["so", "ok", "yes", "well"]

def make_chunk(enc, line, pad_offset=0):
    words = []
    k = pad_offset
    while True:
        text = line + "".join(" " + w for w in words) + "\n"
        n = len(enc(text))
        if n == CHUNK:
            return text
        if n < CHUNK:
            words.append(PAD_TEXT[k % len(PAD_TEXT)]); k += 1
            continue
        # overshoot: drop last word, try one-token fillers
        words.pop()
        for f in FILLERS:
            t = line + "".join(" " + w for w in words + [f]) + "\n"
            if len(enc(t)) == CHUNK:
                return t
        words.append(FILLERS[0])  # extend with one-token word and continue
        if len(enc(line + "".join(" " + w for w in words) + "\n")) > CHUNK:
            raise RuntimeError("cannot align chunk: " + line)

def make_fact_chunk(enc, line, pad_offset=0):
    """Padding goes in a preceding line by the other speaker, so the fact ends the chunk."""
    other = "Joel:" if line.startswith("Mara:") else "Mara:"
    words = []
    k = pad_offset
    def render(ws):
        return other + "".join(" " + w for w in ws) + "\n" + line + "\n"
    while True:
        n = len(enc(render(words)))
        if n == CHUNK:
            return render(words)
        if n < CHUNK:
            words.append(PAD_TEXT[k % len(PAD_TEXT)]); k += 1
            continue
        words.pop()
        for f in FILLERS:
            if len(enc(render(words + [f]))) == CHUNK:
                return render(words + [f])
        raise RuntimeError("cannot align fact chunk: " + line)

def build(enc, layout):
    """layout: list of ('fact', i) or ('filler', j). Returns text, ids, chunk table."""
    texts = []
    for pos, (kind, idx) in enumerate(layout):
        if kind == "fact":
            t = make_fact_chunk(enc, FACTS[idx]["line"], pad_offset=7 * pos)
            if pos == 0:
                t = None
                # header shares the first chunk; rebuild with the header in front of the padding line
                words_line = FACTS[idx]["line"]
                t = make_fact_chunk(lambda x: enc(HEADER + x), words_line, pad_offset=7 * pos)
                t = HEADER + t
        else:
            line = FILLER[idx % len(FILLER)]
            if pos == 0:
                line = HEADER + line
            t = make_chunk(enc, line, pad_offset=7 * pos)
        texts.append(t)
    ids = []
    for t in texts:
        ids += enc(t)
    text = "".join(texts)
    assert enc(text) == ids, "concatenated tokenization differs"
    assert len(ids) == CHUNK * len(layout), len(ids)
    return text, ids, [{"chunk": i, "kind": k, "idx": j} for i, (k, j) in enumerate(layout)]

def layout_recent(n_before=4):
    """Facts in the last three chunks: tart 3rd-last, locker 2nd-last, tortoise last."""
    return [("filler", j) for j in range(n_before)] + [("fact", 2), ("fact", 1), ("fact", 0)]

def layout_distance(n_after):
    """Facts first (tortoise, locker, tart), then n_after filler chunks."""
    return [("fact", 0), ("fact", 1), ("fact", 2)] + [("filler", j) for j in range(n_after)]

def fact_distance(chunks, fact_idx):
    """Chunks written after the fact's chunk (0 = fact is the last chunk)."""
    pos = next(c["chunk"] for c in chunks if c["kind"] == "fact" and c["idx"] == fact_idx)
    return len(chunks) - 1 - pos
