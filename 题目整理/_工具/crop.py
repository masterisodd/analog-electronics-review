import sys, os, json, re
from PIL import Image

NUM_RE = re.compile(r'^\s*(\d{1,2})\.(\d{1,2})\.(\d{1,3})(?!\d)')
TERM_RE = re.compile(r'部分习题答案|习题答案|二维码')

def norm(s):
    s = s.replace('\u3000', ' ')
    s = s.translate({0xFF10 + i: ord(str(i)) for i in range(10)})
    s = s.replace('．', '.').replace('。', '.').replace('，', '.').replace('·', '.').replace('・', '.')
    return s

def toks(s):
    """'1.4.1' -> 允许数字间任意非数字的匹配"""
    s = norm(s)
    digits = re.findall(r'\d+', s)
    if not digits:
        return None
    return re.compile(r'\D*'.join(map(re.escape, digits)))

def find_page(data, img_path):
    base = os.path.basename(img_path).lower()
    for pg in data:
        if os.path.basename(pg.get('file', '')).lower() == base:
            return pg
    return None

def main():
    # usage: crop.py <pagePng> <ocrJson> <token> <outPng> [topPad] [gap] [y0] [y1]
    img_path, json_path, token, out_path = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    top_pad = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    gap = int(sys.argv[6]) if len(sys.argv) > 6 else 10
    y0_ov = int(sys.argv[7]) if len(sys.argv) > 7 else None
    y1_ov = int(sys.argv[8]) if len(sys.argv) > 8 else None

    data = json.load(open(json_path, encoding='utf-8-sig'))
    if isinstance(data, dict):
        data = [data]
    pg = find_page(data, img_path)
    if pg is None:
        print("ERR: image not in json"); sys.exit(2)
    lines = pg.get('lines', [])
    if isinstance(lines, dict):
        lines = [lines]
    lines = sorted(lines, key=lambda d: d.get('y', 0))
    W, H = pg.get('width'), pg.get('height')

    pat = toks(token)
    idx = None
    for i, ln in enumerate(lines):
        if pat and pat.search(norm(ln.get('text', ''))):
            idx = i
            break
    if idx is None:
        print("ERR: token not found on this page"); sys.exit(3)

    top = max(0, lines[idx].get('y', 0) - top_pad)
    bottom = None
    for ln in lines[idx + 1:]:
        lt = norm(ln.get('text', ''))
        if NUM_RE.match(lt):
            bottom = ln.get('y', 0) - gap
            break
        if TERM_RE.search(lt):
            bottom = ln.get('y', 0) - max(gap, 46)
            break
    if bottom is None:
        last = lines[-1]
        bottom = min(H, last.get('y', 0) + last.get('h', 40) + gap * 2)
    if y0_ov is not None:
        top = y0_ov
    if y1_ov is not None:
        bottom = y1_ov
    bottom = max(bottom, top + 60)

    im = Image.open(img_path)
    box = (int(W * 0.01), int(top), int(W * 0.99), int(min(bottom, H)))
    im.crop(box).save(out_path)
    print(f"OK token={token} box={box} -> {out_path}")

main()
