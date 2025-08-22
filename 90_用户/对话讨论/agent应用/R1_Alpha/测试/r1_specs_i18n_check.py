# -*- coding: utf-8 -*-
import os
import re
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = r"d:\\00-G.工作\\0-AI工作区\\0817_10人完美流程\\90_用户\\对话讨论\\agent应用\\R1_Alpha"
WIREFRAME_DIR = os.path.join(BASE, "线框")
SPEC_MD = os.path.join(BASE, "规范", "R1_Alpha_接口与配置默认清单.md")
ARTIFACT_DIR = os.path.join(BASE, "工件")

SVG_SPEC_GROUP_RE = re.compile(r"<g[^>]*id=\"SpecNotes-[^\"]+\"[\s\S]*?</g>", re.MULTILINE)
DESC_CDATA_RE = re.compile(r"<desc>\s*<!\[CDATA\[(.*?)]\]>\s*</desc>", re.DOTALL)
PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")


def extract_specnotes_keys_and_vars(svg_text):
    keys = set()
    vars_by_key = {}
    for grp in SVG_SPEC_GROUP_RE.findall(svg_text):
        desc_match = DESC_CDATA_RE.search(grp)
        if not desc_match:
            continue
        cdata = desc_match.group(1).strip()
        try:
            data = json.loads(cdata)
        except Exception:
            # Try to fix trailing commas or BOM issues in minimal way
            cdata_fixed = re.sub(r",\s*}\s*$", "}", cdata)
            cdata_fixed = re.sub(r",\s*]", "]", cdata_fixed)
            data = json.loads(cdata_fixed)
        def walk(obj):
            if isinstance(obj, dict):
                # capture (key,text)
                if "key" in obj:
                    k = obj.get("key")
                    t = obj.get("text", "")
                    if isinstance(k, str):
                        keys.add(k)
                        if isinstance(t, str):
                            vars_by_key[k] = set(PLACEHOLDER_RE.findall(t))
                for v in obj.values():
                    walk(v)
            elif isinstance(obj, list):
                for v in obj:
                    walk(v)
        walk(data)
    return keys, vars_by_key


def load_i18n_from_spec_md(md_path: str):
    """Robustly parse all JSON objects in the MD that contain zh-CN and en-US and merge them."""
    text = Path(md_path).read_text(encoding='utf-8')

    zh_map: dict[str, str] = {}
    en_map: dict[str, str] = {}

    objs = []
    stack = 0
    start = None
    for i, ch in enumerate(text):
        if ch == '{':
            if stack == 0:
                start = i
            stack += 1
        elif ch == '}':
            if stack > 0:
                stack -= 1
                if stack == 0 and start is not None:
                    candidate = text[start:i+1]
                    try:
                        obj = json.loads(candidate)
                        if isinstance(obj, dict) and 'zh-CN' in obj and 'en-US' in obj:
                            objs.append(obj)
                    except Exception:
                        pass
                    start = None

    if not objs:
        raise RuntimeError("i18n mapping JSON not found in spec MD")

    for obj in objs:
        zh = obj.get('zh-CN', {})
        en = obj.get('en-US', {})
        if isinstance(zh, dict):
            zh_map.update(zh)
        if isinstance(en, dict):
            en_map.update(en)

    var_re = re.compile(r"\{([a-zA-Z0-9_]+)\}")
    zh_vars = {k: sorted(set(var_re.findall(v))) for k, v in zh_map.items()}
    en_vars = {k: sorted(set(var_re.findall(v))) for k, v in en_map.items()}

    return set(zh_map.keys()), set(en_map.keys()), zh_vars, en_vars


def main():
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    spec_keys = set()
    spec_vars = {}
    # scan all svg files
    if os.path.isdir(WIREFRAME_DIR):
        for name in os.listdir(WIREFRAME_DIR):
            if name.lower().endswith('.svg'):
                p = os.path.join(WIREFRAME_DIR, name)
                try:
                    with open(p, 'r', encoding='utf-8') as f:
                        text = f.read()
                    k, v = extract_specnotes_keys_and_vars(text)
                    spec_keys |= k
                    spec_vars.update(v)
                except Exception as e:
                    pass
    # load i18n mapping from spec md
    zh_keys, en_keys, zh_vars, en_vars = load_i18n_from_spec_md(SPEC_MD)

    missing_keys = sorted(list(spec_keys - zh_keys))
    orphan_keys = sorted(list(zh_keys - spec_keys))
    placeholder_mismatch = []
    for k in sorted(list(spec_keys & zh_keys)):
        s_vars = spec_vars.get(k, set())
        i_vars = set(zh_vars.get(k, []))
        if s_vars != i_vars:
            placeholder_mismatch.append({
                'key': k,
                'spec': sorted(list(s_vars)),
                'i18n': sorted(list(i_vars))
            })
    # ensure keys exist in en-US too
    missing_en = sorted(list(spec_keys - en_keys))

    diff = {
        'missing_keys': missing_keys,
        'orphan_keys': orphan_keys,
        'placeholder_mismatch': placeholder_mismatch,
        'missing_en_keys': missing_en,
    }

    ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    report = {
        'suite_id': 'R1_ALPHA_2025_08_21',
        'case_id': 'S01_SPECS_TO_I18N_KEYS',
        'timestamp': ts,
        'version': 'r1.alpha.v0.3',
        'result': 'pass' if not (missing_keys or placeholder_mismatch or missing_en) else 'fail',
        'diff': diff,
        'artifacts': [ {'type':'json','name':'specs_i18n_diff','path': os.path.join(ARTIFACT_DIR, 'specs_i18n_diff.json')} ]
    }

    with open(os.path.join(ARTIFACT_DIR, 'specs_i18n_diff.json'), 'w', encoding='utf-8') as f:
        json.dump(diff, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ARTIFACT_DIR, 'specs_i18n_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(json.dumps(report, ensure_ascii=False))

if __name__ == '__main__':
    main()