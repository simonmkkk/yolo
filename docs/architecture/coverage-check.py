#!/usr/bin/env python3
"""Coverage receipt: prove the diagrams match the code, line by line.

Ground truth = every statement ast finds in main.py / convertonnx.py at the
pinned revision.  Citations = `sources` in the architecture IR + the `L<n>`
ranges written into each workflow node's sublabel.

Exit code 0 only when every ast statement of both files is cited by at least one node
of the two diagrams, and no citation is a phantom (out of range, single-line cite on a
non-statement line, or a range containing no statement start).
"""
import ast, json, os, re, sys

REPO = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join('..', '..'))
FILES = {
    'main.py': os.path.join(REPO, 'main.py'),
    'convertonnx.py': os.path.join(REPO, 'convertonnx.py'),
}
ARCH_JSON = sys.argv[2] if len(sys.argv) > 2 else 'yolo-components.architecture.json'
FLOW_JSON = sys.argv[3] if len(sys.argv) > 3 else 'yolo-control.workflow.json'

# ---- ground truth -------------------------------------------------------
truth, srcs = {}, {}
for name, path in FILES.items():
    text = open(path, encoding='utf-8').read()
    srcs[name] = text.splitlines()
    stmts = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.stmt):
            stmts.append((node.lineno, node.end_lineno, type(node).__name__))
    truth[name] = sorted(set(stmts))

total_stmts = sum(len(v) for v in truth.values())

# ---- citations ----------------------------------------------------------
cited = {name: set() for name in FILES}
anchors = []          # (file, line, label, owner)
phantom = []

def cite(name, lo, hi, owner):
    """區間引用可跨越空行/註解；單行引用必須命中某條敘述，否則算幽靈引用。"""
    if lo < 1 or hi > len(srcs[name]):
        phantom.append((name, lo, owner, '行號超出檔案長度')); return
    stmts = truth[name]
    if lo == hi and not any(a <= lo <= b for a, b, _ in stmts):
        phantom.append((name, lo, owner, f'單行引用 L{lo} 不是敘述行（{srcs[name][lo-1].strip()!r}）'))
    if not any(a >= lo and a <= hi for a, b, _ in stmts):
        phantom.append((name, lo, owner, f'範圍 L{lo}-{hi} 內沒有任何敘述起點'))
    for ln in range(lo, hi + 1):
        cited[name].add(ln)

for f in (ARCH_JSON, FLOW_JSON):
    if not os.path.exists(f):
        print('缺少 IR：', f); sys.exit(2)

arch = json.load(open(ARCH_JSON, encoding='utf-8'))
for comp in arch['components']:
    for s in comp.get('sources', []):
        name = os.path.basename(s['path'])
        if name not in FILES:
            phantom.append((name, s['line'], comp['id'], '檔案不在覆蓋範圍')); continue
        anchors.append((name, s['line'], s.get('label', ''), comp['id']))
        cite(name, s['line'], s['line'], f"arch:{comp['id']}")

flow = json.load(open(FLOW_JSON, encoding='utf-8'))
lane_file = {l['id']: ('convertonnx.py' if l['id'] == 'offline' else 'main.py') for l in flow['lanes']}
for node in flow['nodes']:
    name = lane_file[node['lane']]
    text = node.get('sublabel', '') + ' ' + node.get('label', '')
    for m in re.finditer(r'L(\d+)(?:-(\d+))?', text):
        lo = int(m.group(1)); hi = int(m.group(2) or m.group(1))
        cite(name, lo, hi, f"flow:{node['id']}")

# ---- verdict ------------------------------------------------------------
uncovered = []
for name, stmts in truth.items():
    for lo, hi, kind in stmts:
        if lo not in cited[name]:
            uncovered.append((name, lo, hi, kind, srcs[name][lo - 1].strip()[:52]))

print(f'ground truth : {total_stmts} 條 ast 敘述（main.py {len(truth["main.py"])}、convertonnx.py {len(truth["convertonnx.py"])}）')
print(f'SRC 錨點     : {len(anchors)} 筆（architecture IR）')
print(f'行號引用     : main.py {len(cited["main.py"])} 行、convertonnx.py {len(cited["convertonnx.py"])} 行')
print()
for name in FILES:
    miss = [u for u in uncovered if u[0] == name]
    print(f'  {name:<16} 覆蓋 {len([s for s in truth[name] if s[0] in cited[name]])}/{len(truth[name])}'
          + ('  ← 未覆蓋：' + ', '.join(f'L{a}-{b} {k} ({t})' for _, a, b, k, t in miss) if miss else '  全部覆蓋'))
print()
if phantom:
    print('幽靈引用（引用到非敘述行，例如空行/註解）：')
    for p in phantom: print('  !!', p)
if uncovered:
    print(f'\n未覆蓋敘述 {len(uncovered)} 條：')
    for u in uncovered: print('  !!', u)
ok = not uncovered and not phantom
print('\n結論：', '100% 對得上 —— 每一條 ast 敘述都被引用，（區間引用可跨越空行；單行引用一律命中敘述行）'
      if ok else f'不通過：未覆蓋 {len(uncovered)}、幽靈引用 {len(phantom)}')
sys.exit(0 if ok else 1)
