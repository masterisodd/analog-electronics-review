import sys, os, json
from rapidocr_onnxruntime import RapidOCR
from PIL import Image


def main():
    # usage: ocr.py <listfile> <outjson>
    listfile, outjson = sys.argv[1], sys.argv[2]
    engine = RapidOCR()
    paths = [l.strip() for l in open(listfile, encoding='utf-8-sig') if l.strip()]
    out = []
    for p in paths:
        try:
            res, _ = engine(p)
            lines = []
            if res:
                for item in res:
                    box, txt, score = item[0], item[1], item[2]
                    xs = [pt[0] for pt in box]
                    ys = [pt[1] for pt in box]
                    lines.append({
                        "text": txt,
                        "x": int(min(xs)), "y": int(min(ys)),
                        "w": int(max(xs) - min(xs)), "h": int(max(ys) - min(ys)),
                        "score": round(float(score), 3),
                    })
            W, H = Image.open(p).size
            out.append({"file": p, "width": W, "height": H, "lines": lines})
            print("ocr done:", os.path.basename(p), "lines=", len(lines))
        except Exception as e:
            out.append({"file": p, "error": str(e)})
            print("ocr FAIL:", os.path.basename(p), e)
    json.dump(out, open(outjson, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("OK pages=%d -> %s" % (len(out), outjson))


main()
