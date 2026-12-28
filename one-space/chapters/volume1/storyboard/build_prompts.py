#!/usr/bin/env python3
"""分鏡 YAML → 英文提示詞 JSONL（不花任何模型 token）。
用法（在 storyboard/ 目錄）：  python3 -I build_prompts.py chap001 [chap002 ...]   或  --all
輸出：prompts/chapNNN.jsonl，每行一格：
  {"id","chapter","aspect_ratio","out","prompt"}
每格最終 prompt = 畫風 + 景別 + 該格出現角色的固定片段 + 該格 prompt（英文，寫在 chapNNN.yaml 的 prompt 欄）。
prompt 欄為空的格會被跳過並在結尾列出。
"""
import sys, json, pathlib, yaml
here = pathlib.Path(__file__).resolve().parent
cfg = yaml.safe_load(open(here/'characters_en.yaml', encoding='utf-8'))
def build(ch):
    d = yaml.safe_load(open(here/f'{ch}.yaml', encoding='utf-8'))
    out, skipped = [], []
    for s in d['sections']:
        for p in s['pages']:
            for q in p['panels']:
                if not str(q.get('prompt') or '').strip():
                    skipped.append(q['id']); continue
                parts = [cfg['style'], cfg['shots'].get(q['shot'], 'medium shot') + '.']
                parts += [cfg['characters'][c] + '.' for c in q.get('chars', []) if c in cfg['characters']]
                parts.append(q['prompt'].strip())
                wide = q['shot'] in cfg['wide_shots']
                out.append({'id': f"{d['chapter']:02d}-{q['id']}", 'chapter': d['chapter'],
                            'aspect_ratio': '16:9' if wide else '3:4',
                            'out': f"images/comic/vol01/{ch}/{q['id']}.png",
                            'prompt': ' '.join(parts)})
    (here/'prompts').mkdir(exist_ok=True)
    with open(here/'prompts'/f'{ch}.jsonl', 'w', encoding='utf-8') as f:
        for o in out: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(f'{ch}: {len(out)} 格寫出' + (f'，{len(skipped)} 格 prompt 為空被跳過' if skipped else ''))
args = sys.argv[1:]
if args == ['--all']: args = sorted(p.stem for p in here.glob('chap*.yaml'))
if not args: sys.exit(__doc__)
for a in args: build(a)
