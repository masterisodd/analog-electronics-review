import sys, os, json, re

NUM_RE = re.compile(r'^\s*(\d{1,2})\.(\d{1,2})\.(\d{1,3})(?!\d)')

def norm(s):
    s = s.replace('\u3000', ' ')
    s = s.translate({0xFF10 + i: ord(str(i)) for i in range(10)})
    s = s.replace('．', '.').replace('。', '.').replace('，', '.').replace('·', '.').replace('・', '.')
    return s

def main():
    json_path = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else None
    buf = []
    def W(s):
        buf.append(s)
    data = json.load(open(json_path, encoding='utf-8-sig'))
    if isinstance(data, dict):
        data = [data]
    for pg in data:
        f = os.path.basename(pg.get('file', '?'))
        if 'error' in pg:
            W(f"### {f}  ERROR {pg['error']}")
            continue
        W_ = pg.get('width', 0)
        lines = pg.get('lines', [])
        if isinstance(lines, dict):
            lines = [lines]
        W(f"### {f}  {W_}x{pg.get('height', 0)}  lines={len(lines)}")
        for ln in lines:
            t = ln.get('text', '')
            y = ln.get('y', 0)
            x = ln.get('x', 0)
            m = NUM_RE.match(norm(t))
            if m:
                W(f"   y={y:5d} x={x:5d}  [{m.group(1)}.{m.group(2)}.{m.group(3)}]  {t[:70]}")
        for ln in lines:
            t = norm(ln.get('text', '')).strip()
            if re.fullmatch(r'\d{1,3}', t) and (ln.get('y', 0) < 300 or ln.get('y', 0) > pg.get('height', 0) - 300):
                W(f"   [pagenum?] y={ln.get('y')}  {t}")
    text = "\n".join(buf)
    if out_path:
        open(out_path, "w", encoding="utf-8").write(text)
        print("scan ->", out_path)
    else:
        print(text)

main()
