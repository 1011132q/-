import json, sys
from pathlib import Path
import tiktoken
p = Path(r"d:\\00-G.工作\\0-AI工作区\\0817_10人完美流程\\90_用户\\token测试\\BATCH3_WINDOW_PROBE_80k_cl100k.txt")
enc = tiktoken.get_encoding("cl100k_base")
text = p.read_text(encoding='utf-8')
TOKENS = len(enc.encode(text))
start = text.find('{')
end = text.rfind('}')
JSON_OK = False
if start != -1 and end != -1 and end > start:
    try:
        json.loads(text[start:end+1])
        JSON_OK = True
    except Exception:
        JSON_OK = False
PREFIX_OK = text.startswith("TOKEN_PROBE_START_80k\n")
anchors = [
    "ANCHOR_END_80k_SALT_DEF456",
    "STATUS_COMPLETE_80k",
    "VERIFICATION_JSON_CLOSED",
]
TAIL = text[end+1:].strip().splitlines() if end != -1 else []
ANCHORS_OK = all(a in TAIL for a in anchors)
print(f"TOKENS={TOKENS} JSON_OK={JSON_OK} PREFIX_OK={PREFIX_OK} ANCHORS_OK={ANCHORS_OK}")
print("TAIL_LINES=", TAIL[-3:])
