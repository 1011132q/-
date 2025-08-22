# -*- coding: utf-8 -*-
import os
import re
import json
from datetime import datetime, timezone
from pathlib import Path

BASE = r"d:\\00-G.工作\\0-AI工作区\\0817_10人完美流程\\90_用户\\对话讨论\\agent应用\\R1_Alpha"
SPEC_MD = os.path.join(BASE, "规范", "R1_Alpha_接口与配置默认清单.md")
ARTIFACT_DIR = os.path.join(BASE, "工件")

PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")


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
    zh_vars = {k: set(var_re.findall(v)) for k, v in zh_map.items()}
    en_vars = {k: set(var_re.findall(v)) for k, v in en_map.items()}

    return zh_map, en_map, zh_vars, en_vars


def sample_value_for(var_name):
    n = var_name.lower()
    if 'pct' in n or 'percent' in n:
        return 0.08
    if 'token' in n or 'count' in n or 'num' in n or 'n' == n:
        return 1234
    if 'top' in n:
        return 5
    if 'name' in n or 'note' in n or 'msg' in n or 'text' in n:
        return "示例"
    if 'id' in n:
        return "id_123"
    return "X"


def interpolate(template, values):
    def repl(m):
        key = m.group(1)
        return str(values.get(key, '{'+key+'}'))
    return PLACEHOLDER_RE.sub(repl, template)


def main():
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    zh, en, zh_vars, en_vars = load_i18n_from_spec_md(SPEC_MD)

    all_keys = sorted(list(set(zh.keys()) | set(en.keys())))

    zh_only = sorted(list(set(zh.keys()) - set(en.keys())))
    en_only = sorted(list(set(en.keys()) - set(zh.keys())))

    placeholder_mismatch = []
    render_errors = []
    fallback_used = []

    for k in all_keys:
        # 变量集合一致性（若两侧都存在）
        if k in zh_vars and k in en_vars and zh_vars[k] != en_vars[k]:
            placeholder_mismatch.append({
                'key': k,
                'zh_vars': sorted(list(zh_vars[k])),
                'en_vars': sorted(list(en_vars[k]))
            })
        # 生成样例变量
        vars_union = set()
        if k in zh_vars:
            vars_union |= zh_vars[k]
        if k in en_vars:
            vars_union |= en_vars[k]
        sample = {vn: sample_value_for(vn) for vn in vars_union}

        # 插值渲染测试（zh 或 en 至少一侧存在即可）
        target_lang = None
        template = None
        if k in zh:
            target_lang = 'zh-CN'
            template = zh[k]
        elif k in en:
            target_lang = 'en-US'
            template = en[k]
            fallback_used.append(k)
        else:
            # 两侧都不存在：理论上不应发生
            render_errors.append({'key': k, 'reason': 'missing_both_languages'})
            continue
        if not isinstance(template, str):
            render_errors.append({'key': k, 'reason': 'template_not_string', 'lang': target_lang})
            continue
        try:
            out = interpolate(template, sample)
            # 检查是否仍有未替换占位符
            leftovers = PLACEHOLDER_RE.findall(out)
            if leftovers:
                render_errors.append({'key': k, 'reason': 'leftover_placeholders', 'placeholders': leftovers, 'lang': target_lang})
        except Exception as e:
            render_errors.append({'key': k, 'reason': 'interpolation_exception', 'error': str(e), 'lang': target_lang})

    diff = {
        'zh_only_keys': zh_only,
        'en_only_keys': en_only,
        'placeholder_mismatch_zh_en': placeholder_mismatch,
        'render_errors': render_errors,
        'fallback_used_keys': sorted(list(fallback_used)),
    }

    ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    result = 'pass' if not placeholder_mismatch and not render_errors else 'fail'

    report = {
        'suite_id': 'R1_ALPHA_2025_08_21',
        'case_id': 'S02_I18N_FALLBACK_AND_INTERPOLATION',
        'timestamp': ts,
        'version': 'r1.alpha.v0.3',
        'result': result,
        'summary': {
            'total_keys': len(all_keys),
            'zh_only': len(zh_only),
            'en_only': len(en_only),
            'fallback_used': len(fallback_used)
        },
        'diff_artifact': os.path.join(ARTIFACT_DIR, 'i18n_fallback_interpolation_diff.json')
    }

    with open(os.path.join(ARTIFACT_DIR, 'i18n_fallback_interpolation_diff.json'), 'w', encoding='utf-8') as f:
        json.dump(diff, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ARTIFACT_DIR, 'i18n_fallback_interpolation_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(json.dumps(report, ensure_ascii=False))

if __name__ == '__main__':
    main()