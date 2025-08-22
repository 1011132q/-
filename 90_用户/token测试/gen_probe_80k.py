import os, sys, json, random, string, time
import tiktoken
from datetime import datetime

# Config
TARGET_TOKENS = 80000
TOKENIZER = os.environ.get("TOKENIZER", "cl100k_base")
OUTPUT_PATH = r"d:\00-G.工作\0-AI工作区\0817_10人完美流程\90_用户\token测试\BATCH3_WINDOW_PROBE_80k_cl100k.txt"

ANCHORS = [
    "ANCHOR_END_80k_SALT_DEF456",
    "STATUS_COMPLETE_80k",
    "VERIFICATION_JSON_CLOSED",
]

enc = tiktoken.get_encoding(TOKENIZER)

PREFIX = "TOKEN_PROBE_START_80k\n"

random.seed(456)

# Build base JSON structure
payload = {
    "meta": {
        "batch": 3,
        "target_tokens": TARGET_TOKENS,
        "tokenizer": TOKENIZER,
        "generator": "auto_prober_v1",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "notes": "包含大量重复的随机数据，用于窗口容量测试"
    },
    "data": [],
    "pad": ""
}

CANDIDATES = list("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_=+!@#$%^&*()[]{};:,.?/\\|~ ")

# chunk factory
ALPHABET = string.ascii_letters + string.digits

def rand_str(n: int) -> str:
    return ''.join(random.choice(ALPHABET) for _ in range(n))

# Token counting helper

def count_tokens(s: str) -> int:
    return len(enc.encode(s))

# Compose full content (prefix + json + anchors)

def compose(json_obj) -> str:
    j = json.dumps(json_obj, ensure_ascii=False, separators=(",", ":"))
    tail = "\n" + "\n".join(ANCHORS) + "\n"
    return PREFIX + j + tail

# Grow data to approach target quickly
approx_chunk_chars = 1200  # roughly ~800-1200 tokens depending on content; we'll adjust later

# Ensure we start well below target
s = compose(payload)
cur = count_tokens(s)

# Add repeated chunks until we're close but below target
while True:
    if cur >= TARGET_TOKENS - 800:  # leave room for fine tuning
        break
    # Each element is an object with repeated strings
    item = {
        "i": len(payload["data"]),
        "blob": rand_str(approx_chunk_chars),
        "rep": rand_str(approx_chunk_chars)
    }
    payload["data"].append(item)
    s = compose(payload)
    new_cur = count_tokens(s)
    # If we overshoot, remove and stop
    if new_cur > TARGET_TOKENS:
        payload["data"].pop()
        s = compose(payload)
        cur = count_tokens(s)
        break
    cur = new_cur

# Fine tune with pad field
pad = []
# First, greedy add medium-sized pads to get within ~100 tokens
MEDIUM = [256, 128, 64, 32, 16, 8, 4]
for size in MEDIUM:
    while True:
        trial = ''.join(random.choice(CANDIDATES) for _ in range(size))
        payload["pad"] += trial
        s2 = compose(payload)
        c2 = count_tokens(s2)
        if c2 > TARGET_TOKENS:
            # revert
            payload["pad"] = payload["pad"][:-size]
            break
        else:
            s = s2
            cur = c2
        if TARGET_TOKENS - cur < size:  # don't over-shoot loop
            break

# Final single-token stepping
while True:
    if cur == TARGET_TOKENS:
        break
    if cur > TARGET_TOKENS:
        # Should not happen due to checks above; in case, backtrack one char
        if payload["pad"]:
            payload["pad"] = payload["pad"][:-1]
            s = compose(payload)
            cur = count_tokens(s)
        else:
            break
        continue
    # Try each candidate to find one that increases token count by the smallest positive delta
    best_c = None
    best_delta = None
    for c in CANDIDATES:
        trial = payload["pad"] + c
        s2 = PREFIX + json.dumps({**payload, "pad": trial}, ensure_ascii=False, separators=(",", ":")) + "\n" + "\n".join(ANCHORS) + "\n"
        c2 = count_tokens(s2)
        delta = c2 - cur
        if delta <= 0:
            continue
        if best_delta is None or delta < best_delta:
            best_delta = delta
            best_c = c
        if best_delta == 1:
            break
    if best_c is None:
        # If no candidate increases, append a small random chunk and continue
        payload["pad"] += random.choice(CANDIDATES)
        s = compose(payload)
        cur = count_tokens(s)
        continue
    payload["pad"] += best_c
    s = compose(payload)
    cur = count_tokens(s)

final_content = compose(payload)
final_tokens = count_tokens(final_content)

assert final_tokens == TARGET_TOKENS, f"Token mismatch: got {final_tokens}, want {TARGET_TOKENS}"

# Write out
with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
    f.write(final_content)

print(f"OK | path={OUTPUT_PATH} | tokens={final_tokens} | tokenizer={TOKENIZER}")
